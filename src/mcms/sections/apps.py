"""The ``mcms_sections`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSSectionsConfig(AppConfig):
    """Shared sections: parts of a page edited once, per site."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.sections"
    label = "mcms_sections"
    verbose_name = "MCMS Shared sections"
