"""Number (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.literal import LiteralValue
from mcms.design.validators.number import NumberValidator


@dataclass(
    frozen=True,
    slots=True,
)
class NumberValue(LiteralValue):
    """
    Represents a literal numeric value.
    """

    value: float

    def _validate(self) -> None:
        NumberValidator.validate(
            self.value,
        )

    def __str__(self) -> str:
        return f"{self.value}"

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "number"
