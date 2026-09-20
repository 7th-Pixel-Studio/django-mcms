from django.contrib import admin
from django.urls import reverse

from mcms_pages.models.pages import PageModel
from django.utils.html import format_html

@admin.register(PageModel)
class PageAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "path",
        "edit_with_mcms",
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: PageModel) -> str:
        url = reverse(
            "mcms_editor:page_edit",
            kwargs={"page_id": obj.pk},
        )

        return format_html(
            '<a class="button" href="{}">Edit with MCMS</a>',
            url,
        )