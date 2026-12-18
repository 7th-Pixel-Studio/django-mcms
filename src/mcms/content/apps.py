"""The ``mcms_content`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSContentConfig(AppConfig):
    """Content: the field types components and data sources are built from."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.content"
    label = "mcms_content"
    verbose_name = "MCMS Content"

    def ready(self) -> None:
        """Create the field registry with every built-in field type."""
        from mcms.content.registry import FieldRegistry, register_builtin_fields

        self.field_registry = FieldRegistry()
        register_builtin_fields(self.field_registry)
