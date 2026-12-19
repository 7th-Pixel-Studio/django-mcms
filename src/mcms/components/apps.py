"""Django application configuration for mcms.components."""

from django.apps import AppConfig

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry


class MCMSComponentsConfig(AppConfig):
    """
    Django application configuration for the MCMS component system.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.components"
    label = "mcms_components"
    verbose_name = "MCMS Components"
    component_registry: ComponentRegistry = ComponentRegistry()

    def ready(self) -> None:
        """Create the component registry with the built-in components."""
        register_builtin_components(self.component_registry)
