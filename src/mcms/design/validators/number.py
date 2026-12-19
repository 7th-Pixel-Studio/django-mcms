"""Number (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class NumberValidator(BaseValidator[float]):
    """
    Validates numeric values.
    """

    @classmethod
    def validate(
        cls,
        value: object,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""
        if isinstance(value, bool):
            raise DesignValidationError("Boolean values are not valid numbers.")

        if not isinstance(value, (int, float)):
            raise DesignValidationError("Value must be a real number.")
