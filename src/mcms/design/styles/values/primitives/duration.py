"""Duration (mcms.design.styles.values.primitives)."""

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
    """Duration value."""

    unit: DurationUnit

    unit_type = DurationUnit

    def _validate(self) -> None:
        DurationValidator.validate(
            self.value,
            self.unit,
        )

    def __str__(self) -> str:
        return f"{self.value}{self.unit}"

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "duration"
