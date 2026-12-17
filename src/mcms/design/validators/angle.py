"""Angle (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.units.angle import AngleUnit
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.number import NumberValidator


class AngleValidator(BaseValidator[tuple[float, AngleUnit]]):
    """Angle validator."""

    @classmethod
    def validate(
        cls,
        value: float,
        unit: AngleUnit,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""

        NumberValidator.validate(value)

        if not isinstance(unit, AngleUnit):
            raise DesignValidationError("Invalid length unit.")
