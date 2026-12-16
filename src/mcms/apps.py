"""Django application configuration for the ``mcms`` runtime app."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSConfig(AppConfig):
    """
    Registers the MCMS runtime with Django.

    The runtime itself is created on first use by :func:`mcms.runtime.get_runtime`,
    not here, so starting Django never touches the database.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms"
    label = "mcms"
    verbose_name = "MCMS"

    def ready(self) -> None:
        """Connect features that span apps (all MCMS apps are ready by now)."""
        from typing import Any

        from django.apps import apps

        from mcms.data.contexts.base import DataContextType
        from mcms.pages.search import SearchDataSourceResolver

        # Typed as Any: AppConfig does not declare attributes set in ready().
        data_app: Any = apps.get_app_config("mcms_data")
        data_app.data_context_executor.resolver.register(
            DataContextType.SEARCH, SearchDataSourceResolver()
        )
