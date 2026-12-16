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
