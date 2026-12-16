from dataclasses import dataclass
from typing import TYPE_CHECKING

from mcms.design.css.compiler import CSSCompiler
from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.styles.resolver import StyleResolver
from mcms.design.styles.style import Style
from mcms.design.theme import Theme

if TYPE_CHECKING:
    from mcms.design.manager import DesignManager


@dataclass(slots=True)
class DesignContext:
    """
    Runtime context for a single design theme.

    A DesignContext provides convenient access to the services required
    to work with a specific Theme instance.

    Unlike DesignManager, which is stateless, a DesignContext always
    operates on exactly one theme.
    """

    theme: Theme

    manager: "DesignManager"

    importer: JSONImporter

    exporter: JSONExporter

    compiler: CSSCompiler

    resolver: StyleResolver

    def compile(self) -> str:
        """
        Compile the current theme into CSS.
        """
        return self.compiler.compile(
            self.theme,
        )

    def export(self) -> dict:
        """
        Export the current theme into a JSON-compatible dictionary.
        """
        return self.exporter.export(
            self.theme,
        )

    def save(
        self,
        path: str,
    ) -> None:
        """
        Save the current theme.
        """
        self.exporter.dump(
            self.theme,
            path,
        )

    def compile_style(self, style: Style):
        """
        Resolve a style in reference to the current theme
        """
        if not style:
            return ""

        resolved_style = self.resolver.resolve(style, self.theme)
        return self.compiler.compile_style(resolved_style, self.theme)

    def resolve_style(
        self,
        identifier: str,
    ):
        """
        Resolve a style by identifier.
        """
        style = self.theme.styles.get(
            identifier,
        )

        return self.resolver.resolve(
            style,
            self.theme,
        )

    def validate(self) -> None:
        """
        Validate every style in the current theme.
        """
        for _, style in self.theme.styles.items():
            self.resolver.resolve(
                style,
                self.theme,
            )

    def clone(self) -> "DesignContext":
        """
        Create another context for the same theme.
        """
        return self.manager.create_context(
            self.theme,
        )

    def replace_theme(
        self,
        theme: Theme,
    ) -> None:
        """
        Replace the active theme.
        """
        self.theme = theme

    @property
    def tokens(self):
        return self.theme.tokens

    @property
    def styles(self):
        return self.theme.styles

    @property
    def breakpoints(self):
        return self.theme.breakpoints

    @property
    def effects(self):
        return self.theme.effects

    @property
    def animations(self):
        return self.theme.animations
