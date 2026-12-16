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
    value: bool

    def _validate(self) -> None:
        BooleanValidator.validate(
            self.value,
        )

    def __str__(self):
        return str(self.value)

    @property
    def type(self):
        return "boolean"
