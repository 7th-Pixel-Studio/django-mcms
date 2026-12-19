"""Django application configuration for :mod:`mcms.design`."""

from types import ModuleType

from django.apps import AppConfig

from mcms.design.builtin import register_builtin_serializers
from mcms.design.css.compiler import CSSCompiler
from mcms.design.manager import DesignManager
from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms.design.styles.resolver import StyleResolver


class MCMSDesignConfig(AppConfig):
    """
    Django application configuration for MCMS Design.

    The application owns the shared runtime services required by the
    design system. It exposes a DesignManager together with the
    ValueSerializationRegistry used for JSON import/export.
    """

    default_auto_field = "django.db.models.BigAutoField"

    name = "mcms.design"

    label = "mcms_design"

    verbose_name = "MCMS Design"

    def __init__(
        self,
        app_name: str,
        app_module: ModuleType | None,
    ) -> None:
        super().__init__(
            app_name,
            app_module,
        )

        self.value_serialization_registry = ValueSerializationRegistry()
        self.resolver: StyleResolver = StyleResolver()

        self.design_manager = DesignManager(
            importer=JSONImporter(self.value_serialization_registry),
            exporter=JSONExporter(self.value_serialization_registry),
            compiler=CSSCompiler(self.resolver),
            resolver=self.resolver,
        )

    def ready(self) -> None:
        """
        Initialise the design system.
        """
        if getattr(self, "_initialised", False):
            return

        register_builtin_serializers(
            self.value_serialization_registry,
        )

        self._initialised = True

    @property
    def manager(self) -> DesignManager:
        """The design manager (importer, exporter, compiler)."""
        return self.design_manager

    @property
    def serializers(self) -> ValueSerializationRegistry:
        """The token value serializers."""
        return self.value_serialization_registry
