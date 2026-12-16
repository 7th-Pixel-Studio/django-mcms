from numbers import Real

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.angle import AngleUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class AngleValidator(BaseValidator[tuple[Real, AngleUnit]]):
    @classmethod
    def validate(
        cls,
        value: Real,
        unit: AngleUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, AngleUnit):
            raise DesignValidationError("Invalid length unit.")
