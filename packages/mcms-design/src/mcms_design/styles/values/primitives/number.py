from dataclasses import dataclass
from numbers import Real

from mcms_design.styles.values.literal import LiteralValue
from mcms_design.validators.number import NumberValidator


@dataclass(
    frozen=True,
    slots=True,
)
class NumberValue(LiteralValue):
    """
    Represents a literal numeric value.
    """

    value: Real

    def _validate(self) -> None:
        NumberValidator.validate(
            self.value,
        )

    def __str__(self):
        return f"{self.value}"

    @property
    def type(self):
        return "number"
