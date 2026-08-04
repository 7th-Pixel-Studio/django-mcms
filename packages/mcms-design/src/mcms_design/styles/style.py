from dataclasses import dataclass, field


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

    def __dict__(self):
        return {
            self.properties,
            self.states,
            self.animations,
            self.effects,
            self.extends
        }