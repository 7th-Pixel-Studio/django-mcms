"""String (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class StringValidator(BaseValidator[str]):
    """
    Validates string values.
    """

    @classmethod
    def validate(
        cls,
        value: str,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""
        if not isinstance(value, str):
            raise DesignValidationError("Value must be a string.")
