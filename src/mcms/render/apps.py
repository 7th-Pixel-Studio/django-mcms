"""Django application configuration for :mod:`mcms.render`."""

from django.apps import AppConfig


class MCMSRenderConfig(AppConfig):
    """The render app: render trees, their serialization and the renderer."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.render"
    label = "mcms_render"
