"""Integer (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.literal import LiteralValue
from mcms.design.validators.integer import IntegerValidator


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

    def __str__(self) -> str:
        return f"{self.value}"

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "integer"
