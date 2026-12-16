"""
Framework-wide constants.
"""

from __future__ import annotations

from typing import Final

# Core Settings
PACKAGE_NAME: Final[str] = "django-mcms"

DEFAULT_LANGUAGE: Final[str] = "en"

DEFAULT_TIMEZONE: Final[str] = "Africa/Nairobi"

#: Prefix of every MCMS setting, e.g. ``MCMS_FILES_STORAGE_ROOT``.
MCMS_PREFIX: Final[str] = "MCMS"


class CheckIDs:
    """
    Ids of the Django system-check messages MCMS reports.

    Errors are ``mcms.E…``, warnings ``mcms.W…``. Ids are never reused, so a
    project can silence one with ``SILENCED_SYSTEM_CHECKS``. The sites check
    uses ``mcms.E101`` (see ``mcms.sites.checks``).
    """

    # Errors
    INVALID_SETTING: Final = "mcms.E001"
    UNKNOWN_SETTING: Final = "mcms.E002"
    EMPTY_SITE_NAME: Final = "mcms.E003"
    REQUIRED_SETTING: Final = "mcms.E004"

    # Warnings
    CACHE_DISABLED: Final = "mcms.W001"
    DEPRECATED_SETTING: Final = "mcms.W002"
