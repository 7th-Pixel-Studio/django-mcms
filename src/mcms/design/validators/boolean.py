"""Boolean (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class BooleanValidator(BaseValidator[bool]):
    """Boolean validator."""

    @classmethod
    def validate(
        cls,
        value: bool,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""

        if not isinstance(value, bool):
            raise DesignValidationError("Invalid boolean value.")
