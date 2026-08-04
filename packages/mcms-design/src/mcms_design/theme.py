from dataclasses import dataclass, field

from mcms_design.styles.registry import StyleRegistry
from mcms_design.tokens.registry import TokenRegistry

from mcms_design.styles.breakpoint import Breakpoint
from mcms_design.styles.breakpoints.registry import BreakpointRegistry

default_breakpoint_registry = BreakpointRegistry()
default_breakpoint_registry.register(Breakpoint(identifier="sm",query="40rem"))
default_breakpoint_registry.register(Breakpoint(identifier="md",query="48rem"))
default_breakpoint_registry.register(Breakpoint(identifier="lg",query="64rem"))
default_breakpoint_registry.register(Breakpoint(identifier="xl",query="80rem"))
default_breakpoint_registry.register(Breakpoint(identifier="2xl",query="96rem"))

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

    breakpoints: BreakpointRegistry = field(
        default_factory=BreakpointRegistry
    )

    tokens: TokenRegistry = field(
        default_factory=TokenRegistry,
    )

    styles: StyleRegistry = field(
        default_factory=StyleRegistry,
    )

    metadata: dict[str, str] = field(
        default_factory=dict,
    )