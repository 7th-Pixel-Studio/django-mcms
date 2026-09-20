from django.contrib import admin
from django.urls import reverse

from mcms_design.models.theme import ThemeModel
from django.utils.html import format_html

@admin.register(ThemeModel)
class ThemeAdmin(admin.ModelAdmin):
    fields = (
        "identifier",
        "name",
        "description",
        "version",
        "author",
    )
     
    list_display = (
        "name",
        "identifier",
        "version",
        "author",
        "edit_with_mcms",
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: ThemeModel) -> str:
        url = reverse(
            "mcms_editor:theme_edit",
            kwargs={"theme_id": obj.pk},
        )

        return format_html(
            '<a class="button" href="{}">Edit with MCMS</a>',
            url,
        )