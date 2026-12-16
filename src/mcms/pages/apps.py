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

    def ready(self) -> None:
        """Redirect a page's old path when its path changes."""
        from django.db.models.signals import post_save, pre_save

        from mcms.pages.models.pages import PageModel
        from mcms.pages.signals import redirect_old_path, remember_old_path

        pre_save.connect(
            remember_old_path, sender=PageModel, dispatch_uid="mcms_pages_old_path"
        )
        post_save.connect(
            redirect_old_path, sender=PageModel, dispatch_uid="mcms_pages_redirect"
        )
