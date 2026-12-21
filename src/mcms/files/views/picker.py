"""The file picker's endpoints (editors only)."""

from __future__ import annotations

from typing import Any

from django.apps import apps
from django.core.paginator import Paginator
from django.http import HttpRequest, JsonResponse
from django.utils.decorators import method_decorator
from django.views import View

from mcms.core.permissions import editor_required
from mcms.files.exceptions import InvalidFileError
from mcms.files.factory import FileFactory
from mcms.files.folders import all_folders, in_folder, normalize_folder
from mcms.files.manager import FileManager
from mcms.files.models.file import FileModel
from mcms.files.validation import validate_upload


def _file_manager() -> FileManager:
    """Return the file manager, looked up when a request arrives (not at import)."""
    config: Any = apps.get_app_config("mcms_files")
    manager: FileManager = config.file_manager
    return manager


@method_decorator(editor_required, name="dispatch")
class FilePickerView(View):
    """Provide files for the MCMS file picker. Editors only."""

    page_size = 24

    def get(self, request: HttpRequest) -> JsonResponse:
        """Return files matching the picker's filters, newest first."""
        # Ids are random UUIDs: order by upload time to show the newest first.
        queryset = FileModel.objects.order_by("-created_at", "name")

        search = request.GET.get("search", "").strip()
        category = request.GET.get("category", "").strip()
        folder = request.GET.get("folder", "").strip()

        if search:
            queryset = queryset.filter(name__icontains=search)

        # "" every file; "/" the top level only; a folder: it and its folders.
        if folder == "/":
            queryset = queryset.filter(folder="")
        elif folder:
            try:
                queryset = queryset.filter(
                    in_folder(normalize_folder(folder), include_subfolders=True)
                )
            except InvalidFileError:
                queryset = queryset.none()

        if category:
            queryset = queryset.filter(category=category)

        paginator = Paginator(queryset, self.page_size)

        try:
            page_number = int(request.GET.get("page", 1))
        except ValueError:
            page_number = 1

        page = paginator.get_page(page_number)

        return JsonResponse(
            {
                "results": [self.serialize_file(file) for file in page.object_list],
                "folders": all_folders(
                    FileModel.objects.exclude(folder="")
                    .values_list("folder", flat=True)
                    .distinct()
                ),
                "pagination": {
                    "page": page.number,
                    "pages": paginator.num_pages,
                    "has_next": page.has_next(),
                    "has_previous": page.has_previous(),
                },
            }
        )

    @staticmethod
    def serialize_file(file: FileModel) -> dict[str, object]:
        """Serialize a FileModel for the picker."""

        return {
            "id": str(file.pk),
            "name": file.name,
            "url": _file_manager().get_url(file.storage_key),
            "category": file.category,
            "folder": file.folder,
            "alt_text": file.alt_text,
            "width": file.width,
            "height": file.height,
        }


@method_decorator(editor_required, name="dispatch")
class FilePickerUploadView(View):
    """Upload a file for use by the MCMS File Picker. Editors only."""

    def post(self, request: HttpRequest) -> JsonResponse:
        """Check and store one uploaded file (``file``); return it for the picker."""
        uploaded_file = request.FILES.get("file")

        if uploaded_file is None:
            return JsonResponse(
                {"error": "No file was provided."},
                status=400,
            )

        try:
            validate_upload(uploaded_file)
            folder = request.POST.get("folder", "").strip()
            folder = "" if folder == "/" else normalize_folder(folder)
        except InvalidFileError as error:
            return JsonResponse({"error": str(error)}, status=400)

        file_manager = _file_manager()
        file = FileFactory().create(uploaded_file)
        file.folder = folder
        new_file = file_manager.create(file=file, content=uploaded_file)

        return JsonResponse(
            {
                "file": {
                    "id": str(new_file.id),
                    "name": new_file.name.rsplit("/", 1)[-1],
                    "url": file_manager.get_url(new_file.storage_key),
                    "category": new_file.category,
                    "folder": new_file.folder,
                    "alt_text": new_file.alt_text,
                    "width": new_file.width,
                    "height": new_file.height,
                },
            }
        )
