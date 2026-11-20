from dataclasses import dataclass, field
from uuid import UUID, uuid4

from mcms_design.styles.registry import StyleRegistry
from mcms_design.tokens.registry import TokenRegistry

from mcms_design.styles.breakpoint import Breakpoint
from mcms_design.styles.breakpoints.registry import BreakpointRegistry

default_breakpoint_registry = BreakpointRegistry()
default_breakpoint_registry.register(
    Breakpoint(identifier="sm", query="(min-width: 40rem)")
)
default_breakpoint_registry.register(
    Breakpoint(identifier="md", query="(min-width: 48rem)")
)
default_breakpoint_registry.register(
    Breakpoint(identifier="lg", query="(min-width: 64rem)")
)
default_breakpoint_registry.register(
    Breakpoint(identifier="xl", query="(min-width: 80rem)")
)
default_breakpoint_registry.register(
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

    def __eq__(self, other: "Theme"):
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
        )
