from django.contrib import admin
from django.urls import reverse

from mcms_layouts.models.layout import LayoutModel
from django.utils.html import format_html

from mcms_layouts.layout import MCMSLayout
from mcms_layouts.manager import LayoutManager

from mcms_render import RenderTree

@admin.register(LayoutModel)
class LayoutAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "identifier",
        "edit_with_mcms",
    )

    fields = (
        "name",
        "identifier"
    )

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
        layout_manager: LayoutManager = apps.get_app_config("mcms").layout_manager
        return layout_manager.create_new(name=obj.name, identifier=obj.identifier, render_tree=obj.render_tree)
