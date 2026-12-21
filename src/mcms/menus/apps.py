"""The ``mcms_menus`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSMenusConfig(AppConfig):
    """Menus: lists of links per site."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.menus"
    label = "mcms_menus"
    verbose_name = "MCMS Menus"
