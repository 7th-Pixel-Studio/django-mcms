"""Length (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.unit import UnitValue
from mcms.design.units.length import LengthUnit
from mcms.design.validators.length import LengthValidator


@dataclass(
    frozen=True,
    slots=True,
)
class LengthValue(
    UnitValue[LengthUnit],
):
    """
    Represents a literal length.
    """

    unit: LengthUnit

    unit_type = LengthUnit

    def _validate(self) -> None:
        LengthValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self) -> str:
        return f"{self.value}{self.unit}"

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "length"
