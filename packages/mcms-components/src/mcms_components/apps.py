"""Django application configuration for mcms_components."""

from django.apps import AppConfig
from mcms_components.builtin import register_builtin_components
from mcms_components.registry import ComponentRegistry


class MCMSComponentsConfig(AppConfig):
    """
    Django application configuration for the MCMS component system.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_components"
    label = "mcms_components"
    verbose_name = "MCMS Components"
    component_registry: ComponentRegistry = ComponentRegistry()
    component_mapping: dict[str, str]

    def ready(self) -> None:
        register_builtin_components(self.component_registry)
