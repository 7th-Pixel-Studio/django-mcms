"""Angle (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.unit import UnitValue
from mcms.design.units.angle import AngleUnit
from mcms.design.validators.angle import AngleValidator


@dataclass(
    frozen=True,
    slots=True,
)
class AngleValue(
    UnitValue[AngleUnit],
):
    """Angle value."""

    unit: AngleUnit

    unit_type = AngleUnit

    def _validate(self) -> None:
        AngleValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self) -> str:
        return f"{self.value}{self.unit}"

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "angle"
