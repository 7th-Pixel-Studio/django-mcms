from dataclasses import dataclass

from mcms_design.styles.values.literal import LiteralValue
from mcms_design.validators.integer import IntegerValidator


@dataclass(
    frozen=True,
    slots=True,
)
class IntegerValue(LiteralValue):
    """
    Represents a literal numeric value.
    """

    value: int

    def _validate(self) -> None:
        IntegerValidator.validate(
            self.value,
        )

    def __str__(self):
        return f"{self.value}"

    @property
    def type(self):
        return "integer"
