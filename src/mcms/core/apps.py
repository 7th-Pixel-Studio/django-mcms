"""
Application configuration for the MCMS Core package.
"""

from django.apps import AppConfig


class MCMSCoreConfig(AppConfig):
    """
    Django application configuration for MCMS Core.

    This application provides the shared abstractions used by every
    MCMS package.
    """

    default_auto_field = "django.db.models.BigAutoField"

    name = "mcms.core"

    label = "mcms_core"

    verbose_name = "MCMS Core"

    def ready(self) -> None:
        """
        Perform application startup tasks.

        Django calls this once the application registry has been fully
        populated.
        """
        from . import checks  # noqa: F401
