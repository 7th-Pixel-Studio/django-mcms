"""The ``mcms_themestore`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSThemeStoreConfig(AppConfig):
    """The theme store: installs reviewed themes and their starters."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.themestore"
    label = "mcms_themestore"
    verbose_name = "MCMS Theme store"

    def ready(self) -> None:
        """Offer store themes' templates in the editor."""
        from mcms.templates.providers import register_template_provider
        from mcms.themestore.editor_templates import theme_templates

        register_template_provider(theme_templates)
