"""Theme (mcms.design)."""

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from mcms.design.styles.breakpoint import Breakpoint
from mcms.design.styles.breakpoints.registry import BreakpointRegistry
from mcms.design.styles.registry import StyleRegistry
from mcms.design.styles.style import Style
from mcms.design.tokens.registry import TokenRegistry

default_breakpoint_registry = BreakpointRegistry()
default_breakpoint_registry.register_breakpoint(
    Breakpoint(identifier="sm", query="(min-width: 40rem)")
)
default_breakpoint_registry.register_breakpoint(
    Breakpoint(identifier="md", query="(min-width: 48rem)")
)
default_breakpoint_registry.register_breakpoint(
    Breakpoint(identifier="lg", query="(min-width: 64rem)")
)
default_breakpoint_registry.register_breakpoint(
    Breakpoint(identifier="xl", query="(min-width: 80rem)")
)
default_breakpoint_registry.register_breakpoint(
    Breakpoint(identifier="2xl", query="(min-width: 96rem)")
)


@dataclass(
    frozen=True,
    slots=True,
)
class Theme:
    """
    Represents a design theme.

    A theme provides concrete implementations of the design
    language through tokens and reusable styles.
    """

    ## Metadata
    identifier: str
    name: str
    description: str
    version: str
    author: str

    id: UUID = field(default_factory=uuid4)

    breakpoints: BreakpointRegistry = field(default_factory=BreakpointRegistry)

    tokens: TokenRegistry = field(
        default_factory=TokenRegistry,
    )

    styles: StyleRegistry = field(
        default_factory=StyleRegistry,
    )

    metadata: dict[str, str] = field(
        default_factory=dict,
    )

    #: Keyframe animations: name → keyframe ("from", "to", "50%") → properties.
    animations: dict[str, dict[str, dict[str, str]]] = field(default_factory=dict)

    #: Effects: name → a style (properties, states, responsive rules) that
    #: styles and elements switch on by name. Compiled to ``.effect-<name>``.
    effects: dict[str, Style] = field(default_factory=dict)

    __hash__ = None  # type: ignore[assignment]  # registries are mutable

    def __eq__(self, other: object) -> bool:
        """Compare metadata, breakpoints, tokens, styles, animations and effects."""
        if not isinstance(other, Theme):
            return NotImplemented

        return (
            self.breakpoints == other.breakpoints
            and self.tokens == other.tokens
            and self.styles == other.styles
            and self.metadata == other.metadata
            and self.identifier == other.identifier
            and self.name == other.name
            and self.description == other.description
            and self.version == other.version
            and self.author == other.author
            and self.animations == other.animations
            and self.effects == other.effects
        )
