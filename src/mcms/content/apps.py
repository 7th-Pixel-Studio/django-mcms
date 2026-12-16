"""
Application configuration for django-mcms.
"""

from django.apps import AppConfig

from mcms.content.fields.string.text import TextField
from mcms.content.registry import FieldRegistry


class MCMSContentConfig(AppConfig):
    """
    Django application configuration for MCMS Content.
    """

    default_auto_field = "django.db.models.BigAutoField"

    name = "mcms.content"

    label = "mcms_content"

    verbose_name = "MCMS Content"

    def ready(self) -> None:
        """
        Initialise the application.

        Creates the application field registry and registers all built-in
        field types.
        """
        self.field_registry = FieldRegistry()
        # self.model_builder_registry = MpdelBuilderRegistry()

        self._register_builtin_fields()
        self._register_builders()

    def _register_builtin_fields(self) -> None:
        """
        Register all built-in MCMS field types.
        """
        self.field_registry.register(TextField)

    def _register_builders(self) -> None:
        """
        Register all builders
        """
        pass
        # self.model_builder_registry.register(
        #     TestModelBuilder,
        # )
