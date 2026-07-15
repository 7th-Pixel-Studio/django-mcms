from __future__ import annotations

from dataclasses import dataclass, field

from mcms_design.styles.property import StyleProperty
from mcms_design.styles.values.base import StyleValue


@dataclass(
    frozen=True,
    slots=True,
)
class Style:
    """
    Represents a design style.

    Styles are immutable design objects that can be merged,
    inherited and resolved.
    """

    properties: dict[
        StyleProperty,
        StyleValue,
    ] = field(
        default_factory=dict,
    )

    states: dict[
        str,
        "Style",
    ] = field(
        default_factory=dict,
    )

    responsive: dict[
        str,
        "Style",
    ] = field(
        default_factory=dict,
    )

    effects: tuple[str, ...] = ()

    animations: tuple[str, ...] = ()

    extends: str | None = None

    @property
    def is_empty(self) -> bool:
        return (
            not self.properties
            and not self.states
            and not self.responsive
            and not self.effects
            and not self.animations
            and self.extends is None
        )