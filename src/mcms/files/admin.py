"""
The file library in the admin: a grid of files, uploads, details and deletion.

Files are deleted through :class:`~mcms.files.manager.FileManager`, so their
bytes go with their records.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from uuid import UUID

from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import reverse

from mcms.files.enums import FileCategory
from mcms.files.exceptions import FileNotFoundError
from mcms.files.factory import FileFactory
from mcms.files.forms import FileUploadForm
from mcms.files.manager import FileManager
from mcms.files.models.file import FileModel

#: The file detail page.
CHANGE_FORM_TEMPLATE = "admin/mcms_files/filemodel/change_form.html"


@dataclass(frozen=True, slots=True)
class FileDetail:
    """
    Presentation data for a file in the admin library.
    """

    file: FileModel
    url: str | None
    is_image: bool
    file_type: str
    file_category: str


if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[FileModel]
else:
    # ModelAdmin is only subscriptable for the type checker.
    _ModelAdmin = admin.ModelAdmin


def _file_manager() -> FileManager:
    """Return the file manager of the files app."""
    from django.apps import apps

    config: Any = apps.get_app_config("mcms_files")
    manager: FileManager = config.file_manager
    return manager


@admin.register(FileModel)
class FileAdmin(_ModelAdmin):
    """
    Django Admin interface for MCMS files.
    """

    list_display = (
        "name",
        "mime_type",
        "size",
        "status",
        "created_at",
    )

    list_filter = ("status", "category")

    readonly_fields = (
        "id",
        "name",
        "mime_type",
        "size",
        "storage_key",
        "status",
        "metadata",
        "created_at",
        "updated_at",
    )

    change_list_template = "admin/mcms_files/filemodel/change_list.html"

    list_per_page = 24
    ordering = ("-created_at",)

    search_fields = (
        "name",
        "mime_type",
        "storage_key",
    )

    change_form_template = CHANGE_FORM_TEMPLATE

    fields = (
        "preview",
        "name",
        "mime_type",
        "size",
        "status",
        "storage_key",
        "metadata",
        "created_at",
        "updated_at",
    )

    class Media:
        """The library's styles."""

        css = {
            "all": ("mcms_files/admin/file_library.css",),
        }

    def add_view(
        self,
        request: HttpRequest,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display and process the MCMS file upload form.
        """

        # This view replaces the admin's own add view, so it must repeat the
        # admin's permission check.
        if not self.has_add_permission(request):
            raise PermissionDenied

        if request.method == "POST":
            form = FileUploadForm(request.POST, request.FILES)

            if form.is_valid():
                file_manager = self._get_file_manager()

                for uploaded_file in form.cleaned_data["upload"]:
                    factory = FileFactory()

                    file = factory.create(
                        uploaded_file,
                    )

                    file_manager.create(file=file, content=uploaded_file)

                self.message_user(
                    request,
                    "Files uploaded successfully.",
                    messages.SUCCESS,
                )

                return redirect(
                    "admin:mcms_files_filemodel_changelist",
                )

        else:
            form = FileUploadForm()

        context = {
            **self.admin_site.each_context(request),
            "title": "Upload files",
            "form": form,
            **(extra_context or {}),
        }

        return TemplateResponse(
            request,
            "admin/mcms_files/filemodel/upload.html",
            context,
        )

    def changelist_view(
        self,
        request: HttpRequest,
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display the file library and handle bulk file actions.
        """
        if request.method == "POST":
            action = request.POST.get("action")

            if action in ("delete_selected", "confirm_delete_selected") and (
                not self.has_delete_permission(request)
            ):
                raise PermissionDenied

            if action == "delete_selected":
                return self._confirm_delete_selected(
                    request,
                )

            if action == "confirm_delete_selected":
                return self._delete_selected(
                    request,
                )

        response = super().changelist_view(
            request,
            extra_context=extra_context,
        )

        context_data = getattr(response, "context_data", None)
        if context_data is not None and "cl" in context_data:
            changelist = context_data["cl"]

            file_manager = self._get_file_manager()

            context_data["file_items"] = [
                self._build_file_detail(file, file_manager)
                for file in changelist.result_list
            ]

        return response

    def _confirm_delete_selected(
        self,
        request: HttpRequest,
    ) -> HttpResponse:
        """
        Display confirmation for the selected files.
        """
        selected_ids = request.POST.getlist("_selected_action")

        if not selected_ids:
            self.message_user(
                request,
                "No files were selected.",
                messages.WARNING,
            )

            return redirect(
                "admin:mcms_files_filemodel_changelist",
            )

        queryset = self.get_queryset(request).filter(
            pk__in=selected_ids,
        )

        selected_files = list(queryset)

        if not selected_files:
            self.message_user(
                request,
                "The selected files could not be found.",
                messages.WARNING,
            )

            return redirect(
                "admin:mcms_files_filemodel_changelist",
            )

        context = {
            **self.admin_site.each_context(request),
            "title": "Delete selected files",
            "selected_files": selected_files,
        }

        return TemplateResponse(
            request,
            "admin/mcms_files/filemodel/delete_selected_confirmation.html",
            context,
        )

    def _delete_selected(
        self,
        request: HttpRequest,
    ) -> HttpResponse:
        """
        Delete the selected files through the MCMS file repository.
        """
        selected_ids = request.POST.getlist("_selected_action")

        if not selected_ids:
            self.message_user(
                request,
                "No files were selected.",
                messages.WARNING,
            )

            return redirect(
                "admin:mcms_files_filemodel_changelist",
            )

        deleted = self._delete_files(selected_ids)

        self.message_user(
            request,
            f"{deleted} file(s) deleted.",
            messages.SUCCESS,
        )

        return redirect(
            "admin:mcms_files_filemodel_changelist",
        )

    def change_view(
        self,
        request: HttpRequest,
        object_id: str,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display the detail page for an MCMS file.
        """
        file = self.get_object(
            request,
            object_id,
        )

        if file is None:
            raise Http404

        if not self.has_view_or_change_permission(request, file):
            raise PermissionDenied

        file_manager = self._get_file_manager()
        file_detail = self._build_file_detail(file, file_manager)

        context = {
            **self.admin_site.each_context(request),
            "title": file.name,
            "subtitle": file.mime_type,
            "file_detail": file_detail,
            "opts": self.model._meta,
            "original": file,
            "object_id": object_id,
            "has_delete_permission": self.has_delete_permission(
                request,
                file,
            ),
            "delete_url": reverse(
                "admin:mcms_files_filemodel_delete",
                args=[file.pk],
            ),
            **(extra_context or {}),
        }

        return TemplateResponse(request, CHANGE_FORM_TEMPLATE, context)

    def _get_file_manager(self) -> FileManager:
        """Return the file manager (storage comes from the settings)."""
        return _file_manager()

    def _build_file_detail(
        self, file: FileModel, file_manager: FileManager
    ) -> FileDetail:
        """
        Build presentation data for a file.
        """

        is_image = file.category == FileCategory.IMAGE.value

        return FileDetail(
            file=file,
            url=file_manager.get_url(file.storage_key),
            is_image=is_image,
            file_type=self._get_file_type(file.mime_type),
            file_category=file.category,
        )

    def _get_file_type(self, mime_type: str) -> str:
        """
        Return a short human-readable file type label.
        """

        file_types: dict[str, str] = {
            "application/pdf": "PDF",
            "application/msword": "DOC",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "DOCX",
            "application/vnd.ms-excel": "XLS",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "XLSX",
            "application/vnd.ms-powerpoint": "PPT",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation": "PPTX",
            "application/zip": "ZIP",
        }

        if mime_type in file_types:
            return file_types[mime_type]

        if mime_type.startswith("video/"):
            return "VIDEO"

        if mime_type.startswith("audio/"):
            return "AUDIO"

        if "/" in mime_type:
            return mime_type.split("/", maxsplit=1)[-1].upper()

        return "FILE"

    def delete_model(
        self,
        request: HttpRequest,
        obj: FileModel,
    ) -> None:
        """
        Delete a file through the MCMS file repository.
        """
        manager = self._get_file_manager()

        manager.delete(obj.id)

    def _delete_files(self, file_ids: list[str]) -> int:
        """Delete the selected files (ids that are not valid are ignored)."""
        manager = self._get_file_manager()
        deleted = 0
        for file_id in file_ids:
            try:
                manager.delete(UUID(file_id))
            except (ValueError, FileNotFoundError):
                continue
            deleted += 1
        return deleted
