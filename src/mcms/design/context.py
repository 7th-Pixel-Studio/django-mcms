"""Context (mcms.design)."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from mcms.design.css.compiler import CSSCompiler
from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.styles.breakpoints.registry import BreakpointRegistry
from mcms.design.styles.registry import StyleRegistry
from mcms.design.styles.resolver import StyleResolver
from mcms.design.styles.style import Style
from mcms.design.theme import Theme
from mcms.design.tokens.registry import TokenRegistry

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

    def export(self) -> dict[str, Any]:
        """
        Export the current theme into a JSON-compatible dictionary.
        """
        return self.exporter.export_dict(self.theme)

    def save(
        self,
        path: str | Path,
    ) -> None:
        """
        Save the current theme as a JSON file.
        """
        self.exporter.export_file(self.theme, Path(path))

    def compile_style(self, style: Style | None) -> str:
        """
        Resolve a style in reference to the current theme
        """
        if not style:
            return ""

        resolved_style = self.resolver.resolve(style, self.theme)
        return self.compiler.compile_style(resolved_style, self.theme)

    def compile_rules(self, style: Style, selector: str) -> str:
        """
        Resolve a style and compile it to CSS rules for ``selector``.

        Used for an element's own style when it has states or responsive
        rules, which an inline ``style`` attribute cannot express.
        """
        resolved_style = self.resolver.resolve(style, self.theme)
        return self.compiler.compile_rules(resolved_style, self.theme, selector)

    def resolve_style(
        self,
        identifier: str,
    ) -> Style:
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
    def tokens(self) -> TokenRegistry:
        """The theme's tokens."""
        return self.theme.tokens

    @property
    def styles(self) -> StyleRegistry:
        """The theme's styles."""
        return self.theme.styles

    @property
    def breakpoints(self) -> BreakpointRegistry:
        """The theme's breakpoints."""
        return self.theme.breakpoints

    @property
    def animations(self) -> dict[str, dict[str, dict[str, str]]]:
        """The theme's keyframe animations."""
        return self.theme.animations

    @property
    def effects(self) -> dict[str, Style]:
        """The theme's effects."""
        return self.theme.effects
