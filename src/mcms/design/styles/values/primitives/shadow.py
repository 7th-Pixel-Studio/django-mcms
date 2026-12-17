"""Shadow (mcms.design.styles.values.primitives)."""

from dataclasses import dataclass

from mcms.design.styles.values.literal import LiteralValue
from mcms.design.validators.shadow import ShadowValidator


@dataclass(
    frozen=True,
    slots=True,
)
class ShadowValue(LiteralValue):
    """
    Represents a literal shadow value.
    """

    value: str

    def _validate(self) -> None:
        ShadowValidator.validate(
            self.value,
        )

    def __str__(self) -> str:
        return self.value

    @property
    def type(self) -> str:
        """The token type this value serializes as."""
        return "shadow"
