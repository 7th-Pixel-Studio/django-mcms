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
        from django.db.models.signals import post_migrate

        from . import checks  # noqa: F401
        from .permissions import ensure_editors_group

        # Create the "MCMS Editors" group and its permissions after migrations.
        # No sender: it must run for every app, after that app's permissions
        # have been created (see ensure_editors_group).
        post_migrate.connect(
            ensure_editors_group,
            dispatch_uid="mcms_core_ensure_editors_group",
        )
