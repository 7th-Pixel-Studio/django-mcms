from dataclasses import dataclass, field

import copy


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
        return Style(
            properties=copy.deepcopy(self.properties),
            states=copy.deepcopy(self.states),
            responsive=copy.deepcopy(self.responsive),
            animations=copy.deepcopy(self.animations),
            extends=self.extends,
        )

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