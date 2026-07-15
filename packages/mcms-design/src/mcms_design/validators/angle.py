from numbers import Real

from mcms_design.validators.number import NumberValidator
from mcms_design.validators.base import BaseValidator
from mcms_design.exceptions import DesignValidationError
from mcms_design.units.angle import AngleUnit

class AngleValidator(BaseValidator[tuple[Real, AngleUnit]]):

    @classmethod
    def validate(
        cls,
        value: Real,
        unit: AngleUnit,
    ) -> None:

        NumberValidator.validate(value)

        if not isinstance(unit, AngleUnit):
            raise DesignValidationError(
                "Invalid length unit."
            )