"""String (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.literal import LiteralValue
from mcms.design.validators.string import StringValidator


@dataclass(
    frozen=True,
    slots=True,
)
class StringValue(LiteralValue):
    """
    Represents a literal string value.
    """

    value: str

    def _validate(self) -> None:
        StringValidator.validate(
            self.value,
        )

    def __str__(self) -> str:
        return self.value

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "string"
