"""Integer (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class IntegerValidator(BaseValidator[int]):
    """
    Validates numeric values.
    """

    @classmethod
    def validate(
        cls,
        value: int,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""
        if not isinstance(value, int):
            raise DesignValidationError("Value must be an integer number.")

        if isinstance(value, bool):
            raise DesignValidationError("Boolean values are not valid numbers.")
