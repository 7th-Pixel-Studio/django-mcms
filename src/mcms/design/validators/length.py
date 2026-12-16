from numbers import Real

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.length import LengthUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class LengthValidator(BaseValidator[tuple[Real, LengthUnit]]):
    @classmethod
    def validate(
        cls,
        value: Real,
        unit: LengthUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, LengthUnit):
            raise DesignValidationError("Invalid length unit.")
