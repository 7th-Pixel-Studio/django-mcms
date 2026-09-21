from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views import View

from mcms_files.models import FileModel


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
            queryset = queryset.filter(file__icontains=search)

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