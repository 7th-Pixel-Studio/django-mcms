from numbers import Real

from mcms_design.validators.number import NumberValidator
from mcms_design.validators.base import BaseValidator
from mcms_design.exceptions import DesignValidationError
from mcms_design.units.length import LengthUnit

class LengthValidator(BaseValidator[tuple[Real, LengthUnit]]):

    @classmethod
    def validate(
        cls,
        value: Real,
        unit: LengthUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, LengthUnit):
            raise DesignValidationError(
                "Invalid length unit."
            )