"""Style (mcms.design.styles)."""

import copy
from dataclasses import dataclass, field
from typing import Any


@dataclass(
    frozen=True,
    slots=True,
)
class Style:
    """
    Represents a design style.

    Styles are immutable design objects that can be merged,
    """

    properties: dict[
        str,
        str,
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

    def clone(self) -> "Style":
        """Return a deep copy of this style."""
        return Style(
            properties=copy.deepcopy(self.properties),
            states=copy.deepcopy(self.states),
            responsive=copy.deepcopy(self.responsive),
            effects=self.effects,
            animations=copy.deepcopy(self.animations),
            extends=self.extends,
        )

    def serialize(self) -> dict[str, Any]:
        """
        Serialize the Style to a dictionary.

        Returns
        -------
        dict[str, any]
            Serialized representation of the Style.
        """
        return {
            "properties": self.properties,
            "states": {
                state: style.serialize() for state, style in self.states.items()
            },
            "responsive": {
                breakpoint: style.serialize()
                for breakpoint, style in self.responsive.items()
            },
            "effects": self.effects,
            "animations": self.animations,
            "extends": self.extends,
        }

    @property
    def is_empty(self) -> bool:
        """Whether the style has no properties, states, breakpoints or effects."""
        return (
            not self.properties
            and not self.states
            and not self.responsive
            and not self.effects
            and not self.animations
            and self.extends is None
        )
