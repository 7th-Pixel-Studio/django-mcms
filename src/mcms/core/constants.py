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

#: The spam trap of POST forms: a field hidden from people that bots fill in.
#: The renderer adds it to every POST form; a submission with it filled in is
#: dropped quietly (``mcms.pages.forms``). Named so it does not clash with a
#: real field such as ``website``.
FORM_HONEYPOT_FIELD: Final[str] = "mcms_website"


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
    # mcms.E003 (empty site name) is retired; never reuse it.
    REQUIRED_SETTING: Final = "mcms.E004"

    # Warnings
    # mcms.W001 (cache disabled) is retired; never reuse it.
    DEPRECATED_SETTING: Final = "mcms.W002"
