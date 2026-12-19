"""Django application configuration for :mod:`mcms.editor`."""

from django.apps import AppConfig


class MCMSEditorConfig(AppConfig):
    """The editor app: editor pages, their static files and endpoints."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.editor"
    label = "mcms_editor"
