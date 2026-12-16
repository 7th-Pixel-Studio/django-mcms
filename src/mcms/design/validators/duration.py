from numbers import Real

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.duration import DurationUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class DurationValidator(BaseValidator[tuple[Real, DurationUnit]]):
    @classmethod
    def validate(
        cls,
        value: Real,
        unit: DurationUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, DurationUnit):
            raise DesignValidationError("Invalid length unit.")
