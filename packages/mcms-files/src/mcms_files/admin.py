from uuid import UUID

from django.contrib import admin, messages
from django.http import HttpRequest, HttpResponse
from django.template.response import TemplateResponse
from django.shortcuts import redirect
from django.urls import URLPattern, reverse
from django.db.models.query import QuerySet
from django.db.models import Q

from mcms_files.factory import FileFactory
from mcms_files.models import FileModel
from mcms_files.forms import FileUploadForm
from mcms_files.manager import FileManager
from mcms_files.enums import FileCategory

from django.core.exceptions import PermissionDenied
from django.http import Http404

from dataclasses import dataclass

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

@admin.register(FileModel)
class FileAdmin(admin.ModelAdmin):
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

    list_filter = (
        "status",
        "category"
    )

    search_fields = (
        "name",
        "mime_type",
    )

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

    change_form_template = (
        "admin/mcms_files/filemodel/change_form.html"
    )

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
        css = {
            "all": (
                "mcms_files/admin/file_library.css",
            ),
        }

    def get_urls(self) -> list[URLPattern]:
        """
        Add the MCMS file upload endpoint to the Admin.
        """

        urls = super().get_urls()

        return urls

    def add_view(
        self,
        request: HttpRequest,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display and process the MCMS file upload form.
        """

        if request.method == "POST":
            form = FileUploadForm(request.POST, request.FILES)

            if not form.is_valid():
                print("FORM ERRORS:", form.errors.as_data())
                print("POST:", request.POST)
                print("FILES:", request.FILES)

            if form.is_valid():
                file_manager = self._get_file_manager()

                for uploaded_file in form.cleaned_data["upload"]:
                    factory = FileFactory()
                    
                    file = factory.create(
                        uploaded_file,
                    )
    
                    file_manager.create(
                        file=file,
                        content=uploaded_file.file
                    )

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

        if hasattr(response, "context_data"):
            changelist = response.context_data["cl"]

            file_manager = self._get_file_manager()

            response.context_data["file_items"] = [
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
        
        selected_count = len(selected_ids)

        self._delete_files(selected_ids)

        self.message_user(
            request,
            f"{selected_count} files deleted successfully.",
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

        return TemplateResponse(
            request,
            self.change_form_template,
            context,
        )

    def _get_file_manager(self) -> FileManager:
        """
        Construct the FileManager used by the Admin.

        Storage configuration is provided by Django settings.
        """

        from django.apps import apps

        return apps.get_app_config("mcms_files").file_manager

    def _get_file_repository(self) -> FileManager:
            """
            Construct the FileManager used by the Admin.
    
            Storage configuration is provided by Django settings.
            """
    
            from django.apps import apps
    
            return apps.get_app_config("mcms_files").file_repository

    def _build_file_detail(
        self,
        file: FileModel,
        file_manager: FileManager
    ) -> FileDetail:
        """
        Build presentation data for a file.
        """

        is_image = file.category == FileCategory.IMAGE.value

        return FileDetail(
            file=file,
            url=file_manager.get_url(
                file.storage_key
            ),
            is_image=is_image,
            file_type=self._get_file_type(file.mime_type),
            file_category=file.category,
        )

    def _get_file_type(self, mime_type: str) -> str:
        """
        Return a short human-readable file type label.
        """

        file_types = {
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

    def _delete_files(
        self,
        file_ids: list[str]
    ) -> None:
        """
        Delete selected files through the MCMS file repository.
        """
        manager = self._get_file_manager()

        for file_id in file_ids:
            manager.delete(UUID(file_id))
