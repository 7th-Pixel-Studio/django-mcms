from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views import View

from mcms_files.models import FileModel
from mcms_files.factory import FileFactory


class FilePickerView(View):
    """Provide files for the MCMS file picker."""

    from django.apps import apps
    
    file_manager = apps.get_app_config("mcms_files").file_manager

    page_size = 24

    def get(self, request):
        """Return files matching the supplied picker filters."""
        queryset = FileModel.objects.order_by("-id")

        search = request.GET.get("search", "").strip()
        category = request.GET.get("category", "").strip()

        if search:
            queryset = queryset.filter(name__icontains=search)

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
                "results": [
                    self.serialize_file(file)
                    for file in page.object_list
                ],
                "pagination": {
                    "page": page.number,
                    "pages": paginator.num_pages,
                    "has_next": page.has_next(),
                    "has_previous": page.has_previous(),
                },
            }
        )

    @staticmethod
    def serialize_file(file: FileModel) -> dict:
        """Serialize a FileModel for the picker."""

        return {
            "id": str(file.pk),
            "name": file.name,
            "url": FilePickerView.file_manager.get_url(
                file.storage_key
            ),
            "category": file.category,
        }


class FilePickerUploadView(View):
    """Upload a file for use by the MCMS File Picker."""

    from django.apps import apps
    file_manager = apps.get_app_config("mcms_files").file_manager

    def post(self, request):
        uploaded_file = request.FILES.get("file")

        if uploaded_file is None:
            return JsonResponse(
                {"error": "No file was provided."},
                status=400,
            )

        factory = FileFactory()

        file = factory.create(uploaded_file)
        new_file = self.file_manager.create(file=file, content=uploaded_file.file)

        return JsonResponse({
            "file": {
                "id": str(new_file.id),
                "name": new_file.name.rsplit("/", 1)[-1],
                "url": self.file_manager.get_url(new_file.storage_key),
                "category": new_file.category,
            },
        })