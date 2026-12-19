"""Length (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.length import LengthUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class LengthValidator(BaseValidator[tuple[float, LengthUnit]]):
    """Length validator."""

    @classmethod
    def validate(
        cls,
        value: float,
        unit: LengthUnit,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""

        NumberValidator.validate(value)

        if not isinstance(unit, LengthUnit):
            raise DesignValidationError("Invalid length unit.")
