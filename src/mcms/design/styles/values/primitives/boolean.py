"""Boolean (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.base import StyleValue
from mcms.design.validators.boolean import BooleanValidator


@dataclass(
    frozen=True,
    slots=True,
)
class BooleanValue(
    StyleValue,
):
    """Boolean value."""

    value: bool

    def _validate(self) -> None:
        BooleanValidator.validate(
            self.value,
        )

    def __str__(self) -> str:
        return str(self.value)

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "boolean"
