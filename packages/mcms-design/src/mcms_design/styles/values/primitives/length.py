from dataclasses import dataclass

from mcms_design.styles.values.unit import UnitValue
from mcms_design.units.length import LengthUnit
from mcms_design.validators.length import LengthValidator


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

    def _validate(self) -> None:
        LengthValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self):
        return f"{self.value}{self.unit}"

    @property
    def type(self):
        return "length"
