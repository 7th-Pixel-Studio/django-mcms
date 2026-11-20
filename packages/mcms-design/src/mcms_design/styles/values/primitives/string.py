from dataclasses import dataclass

from mcms_design.styles.values.literal import LiteralValue
from mcms_design.validators.string import StringValidator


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

    def __str__(self):
        return self.value

    @property
    def type(self):
        return "string"
