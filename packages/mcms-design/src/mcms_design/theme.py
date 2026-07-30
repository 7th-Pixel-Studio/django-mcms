from dataclasses import dataclass, field

from mcms_design.styles.registry import StyleRegistry
from mcms_design.tokens.registry import TokenRegistry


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

    tokens: TokenRegistry = field(
        default_factory=TokenRegistry,
    )

    styles: StyleRegistry = field(
        default_factory=StyleRegistry,
    )

    metadata: dict[str, str] = field(
        default_factory=dict,
    )