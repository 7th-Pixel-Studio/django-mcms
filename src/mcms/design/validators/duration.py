"""Duration (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.duration import DurationUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class DurationValidator(BaseValidator[tuple[float, DurationUnit]]):
    """Duration validator."""

    @classmethod
    def validate(
        cls,
        value: float,
        unit: DurationUnit,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""

        NumberValidator.validate(value)

        if not isinstance(unit, DurationUnit):
            raise DesignValidationError("Invalid length unit.")
