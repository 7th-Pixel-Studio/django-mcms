"""The layouts admin: list and create layouts; edit them in the MCMS editor."""

from __future__ import annotations

from typing import Any

from django.apps import apps
from django.contrib import admin
from django.forms import ModelForm
from django.http import HttpRequest
from django.urls import reverse
from django.utils.html import format_html

from mcms.layouts.layout import MCMSLayout
from mcms.layouts.manager import LayoutManager
from mcms.layouts.models.layout import LayoutModel
from mcms.sites.admin_base import SiteScopedModelAdmin


def _layout_manager() -> LayoutManager:
    """Return the layout manager of the layouts app."""
    config: Any = apps.get_app_config("mcms_layouts")
    manager: LayoutManager = config.layout_manager
    return manager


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
        """A button that opens the layout in the MCMS editor."""
        url = reverse("mcms_editor:layout_edit", kwargs={"layout_id": obj.pk})
        return format_html('<a class="button" href="{}">Edit with MCMS</a>', url)

    def save_model(
        self, request: HttpRequest, obj: LayoutModel, form: ModelForm[Any], change: bool
    ) -> None:
        """Create new layouts through the manager (with an empty tree)."""
        if not change:
            self.init_layout(obj)
            return
        super().save_model(request, obj, form, change)

    def init_layout(self, obj: LayoutModel) -> MCMSLayout:
        """Create and store a new layout from the admin form's values."""
        layout = _layout_manager().create_new(
            name=obj.name, identifier=obj.identifier, site_id=obj.site_id
        )
        # The admin keeps using ``obj`` after saving (messages, redirects).
        obj.pk = layout.id
        return layout
