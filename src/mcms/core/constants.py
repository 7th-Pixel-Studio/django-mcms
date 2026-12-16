"""
Framework-wide constants.
"""

from typing import Final

# Core Settings
PACKAGE_NAME: str = "django-mcms"

DEFAULT_LANGUAGE: str = "en"

DEFAULT_TIMEZONE: str = "Africa/Nairobi"

MCMS_PREFIX: Final[str] = "MCMS"


# Check Codes
class CheckIDs:
    # Error Codes
    CHECK_INVALID_SETTING: Final = "mcms.E001"
    CHECK_UNKNOWN_SETTING: Final = "mcms.E002"
    CHECK_EMPTY_SITE_NAME: Final = "mcms.E003"

    # Warning Codes
    CHECK_CACHE_DISABLED: Final = "mcms.W001"
