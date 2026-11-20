from pathlib import Path
import copy

from mcms_design.css.compiler import CSSCompiler
from mcms_design.context import DesignContext
from mcms_design.serialization.exporter import JSONExporter
from mcms_design.serialization.importer import JSONImporter
from mcms_design.serialization.registry import ValueSerializationRegistry
from mcms_design.styles.resolver import StyleResolver
from mcms_design.theme import Theme


class DesignManager:
    """
    High-level entry point into the design system.

    The manager is intentionally stateless. It is responsible for
    creating runtime DesignContexts and coordinating theme
    import/export operations.
    """

    def __init__(
        self,
        *,
        importer: JSONImporter | None = None,
        exporter: JSONExporter | None = None,
        compiler: CSSCompiler | None = None,
        resolver: StyleResolver | None = None,
    ) -> None:
        self.resolver = resolver or StyleResolver()

        self.compiler = compiler or CSSCompiler(
            resolver=self.resolver,
        )

        self.importer = importer or JSONImporter(
            value_serialization_registry=ValueSerializationRegistry(),
        )

        self.exporter = exporter or JSONExporter(
            value_serialization_registry=ValueSerializationRegistry(),
        )

    def create_context(
        self,
        theme: Theme,
    ) -> DesignContext:
        """
        Create a runtime context for a theme.
        """
        return DesignContext(
            theme=theme,
            manager=self,
            importer=self.importer,
            exporter=self.exporter,
            compiler=self.compiler,
            resolver=self.resolver,
        )

    def load_theme(
        self,
        path: str | Path,
    ) -> DesignContext:
        """
        Load a theme from disk and create a context.
        """
        theme = self.importer.import_file(
            path,
        )

        return self.create_context(
            theme,
        )

    def save_theme(
        self,
        context: DesignContext,
        path: str | Path,
    ) -> None:
        """
        Save a context's theme to disk.
        """
        self.exporter.export_file(
            context.theme,
            path,
        )

    def import_theme(
        self,
        data: dict,
    ) -> DesignContext:
        """
        Import a theme from a JSON-compatible dictionary.
        """
        theme = self.importer.import_theme(
            data,
        )

        return self.create_context(
            theme,
        )

    def export_theme(
        self,
        context: DesignContext,
    ) -> dict:
        """
        Export a context's theme.
        """
        return self.exporter.export(
            context.theme,
        )

    def clone(self) -> DesignContext:
        return self.manager.create_context(
            copy.deepcopy(self.theme),
        )
