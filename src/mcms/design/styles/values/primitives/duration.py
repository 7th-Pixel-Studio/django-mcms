from dataclasses import dataclass

from mcms.design.styles.values.unit import UnitValue
from mcms.design.units.duration import DurationUnit
from mcms.design.validators.duration import DurationValidator


@dataclass(
    frozen=True,
    slots=True,
)
class DurationValue(
    UnitValue[DurationUnit],
):
    unit: DurationUnit

    def _validate(self) -> None:
        DurationValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self):
        return f"{self.value}{self.unit}"

    @property
    def type(self):
        return "duration"
