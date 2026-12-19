"""The ``mcms_layouts`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSLayoutsConfig(AppConfig):
    """Layouts: shared page frames, per site."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.layouts"
    label = "mcms_layouts"
    verbose_name = "MCMS Layouts"

    def ready(self) -> None:
        """Create the layout manager."""
        from mcms.layouts.manager import LayoutManager
        from mcms.layouts.registry import LayoutRegistry

        self.layout_manager: LayoutManager = LayoutManager(LayoutRegistry())
