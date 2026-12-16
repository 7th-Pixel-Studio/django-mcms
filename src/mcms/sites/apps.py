"""Django application configuration for ``mcms.sites``."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSSitesConfig(AppConfig):
    """Registers ``mcms.sites`` with Django."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.sites"
    label = "mcms_sites"
    verbose_name = "MCMS Sites"

    def ready(self) -> None:
        """Register the system check that ``django.contrib.sites`` is installed."""
        from mcms.sites import checks  # noqa: F401
