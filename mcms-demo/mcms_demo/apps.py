"""Django application configuration for the demo site."""

from __future__ import annotations

from django.apps import AppConfig, apps
from mcms.core.access import AccessRule, Audience


class MCMSDemoConfig(AppConfig):
    """The demo site: a sample data model and demo content for MCMS."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_demo"
    label = "mcms_demo"
    verbose_name = "MCMS Demo"

    def ready(self) -> None:
        """Register the demo's data source so pages can bind to destinations."""
        from mcms_demo.models.destination import Destination

        data_registry = apps.get_app_config("mcms_data").data_registry  # type: ignore[attr-defined]
        data_registry.register(
            "destinations",
            Destination,
            fields=["title", "image", "summary"],
            # A page such as /destinations/<title>/ can show one destination.
            lookup_fields=["title"],
            ordering=["title"],
            label="Destinations",
            field_access={"summary": AccessRule(Audience.SIGNED_IN)}
        )
