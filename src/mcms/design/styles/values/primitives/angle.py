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
    unit: AngleUnit

    def _validate(self) -> None:
        AngleValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self):
        return f"{self.value}{self.unit}"

    @property
    def type(self):
        return "angle"
