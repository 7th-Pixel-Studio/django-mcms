from numbers import Real

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class NumberValidator(BaseValidator[Real]):
    """
    Validates numeric values.
    """

    @classmethod
    def validate(
        cls,
        value: Real,
    ) -> None:
        if not isinstance(value, Real):
            raise DesignValidationError("Value must be a real number.")

        if isinstance(value, bool):
            raise DesignValidationError("Boolean values are not valid numbers.")
