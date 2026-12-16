"""Django application configuration for ``mcms.pages``."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSPagesConfig(AppConfig):
    """
    Django application configuration for mcms.pages.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.pages"
    label = "mcms_pages"
    verbose_name = "MCMS Pages"
