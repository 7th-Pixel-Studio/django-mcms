from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from mcms.layouts.manager import LayoutManager
from mcms.layouts.models.layout import LayoutModel
from mcms.sites.admin_base import SiteScopedModelAdmin


@admin.register(LayoutModel)
class LayoutAdmin(SiteScopedModelAdmin):
    """List and create layouts; editors see only their sites' layouts."""

    list_display = (
        "name",
        "site",
        "identifier",
        "edit_with_mcms",
    )
    list_filter = ("site",)

    fields = ("site", "name", "identifier")

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: LayoutModel) -> str:
        url = reverse(
            "mcms_editor:layout_edit",
            kwargs={"layout_id": obj.pk},
        )

        return format_html(
            '<a class="button" href="{}">Edit with MCMS</a>',
            url,
        )

    def save_model(self, request, obj: LayoutModel, form, change):
        if not change:
            self.init_layout(obj)
            return

        super().save_model(request, obj, form, change)

    def init_layout(self, obj: LayoutModel):
        from django.apps import apps

        layout_manager: LayoutManager = apps.get_app_config(
            "mcms_layouts"
        ).layout_manager
        layout = layout_manager.create_new(
            name=obj.name, identifier=obj.identifier, site_id=obj.site_id
        )
        # The admin keeps using ``obj`` after saving (messages, redirects).
        obj.pk = layout.id
        return layout
