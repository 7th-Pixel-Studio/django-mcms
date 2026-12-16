"""System checks for ``mcms.sites``."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from django.apps import AppConfig, apps
from django.core.checks import CheckMessage, Error, register

#: Check id reported when ``django.contrib.sites`` is missing.
SITES_NOT_INSTALLED: str = "mcms.E101"


@register()
def check_sites_framework(
    app_configs: Sequence[AppConfig] | None = None, **kwargs: Any
) -> list[CheckMessage]:
    """
    Report an error when ``django.contrib.sites`` is not installed.

    MCMS stores every page and layout against a site, so Django's sites
    framework is required.
    """
    if apps.is_installed("django.contrib.sites"):
        return []
    return [
        Error(
            "MCMS needs Django's sites framework.",
            hint='Add "django.contrib.sites" to INSTALLED_APPS and set SITE_ID '
            "(for a single site) or create one Site per domain.",
            id=SITES_NOT_INSTALLED,
        )
    ]
