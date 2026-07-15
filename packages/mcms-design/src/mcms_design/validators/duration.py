from numbers import Real

from mcms_design.validators.number import NumberValidator
from mcms_design.validators.base import BaseValidator
from mcms_design.exceptions import DesignValidationError
from mcms_design.units.duration import DurationUnit

class DurationValidator(BaseValidator[tuple[Real, DurationUnit]]):

    @classmethod
    def validate(
        cls,
        value: Real,
        unit: DurationUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, DurationUnit):
            raise DesignValidationError(
                "Invalid length unit."
            )