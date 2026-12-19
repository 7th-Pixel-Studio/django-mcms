"""Color (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.literal import LiteralValue
from mcms.design.validators.color import ColorValidator


@dataclass(frozen=True, slots=True)
class ColorValue(LiteralValue):
    """
    Represents a literal colour.

    The value is stored using its canonical representation.

    Supported formats are validated during construction.
    """

    value: str

    def _validate(self) -> None:
        ColorValidator.validate(self.value)

    def __str__(self) -> str:
        return self.value

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "color"
