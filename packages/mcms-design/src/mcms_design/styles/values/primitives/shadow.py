from dataclasses import dataclass

from mcms_design.styles.values.literal import LiteralValue
from mcms_design.validators.shadow import ShadowValidator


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

    def __str__(self):
        return self.value

    @property
    def type(self):
        return "shadow"
