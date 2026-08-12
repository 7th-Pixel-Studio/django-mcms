from mcms_design.exceptions import DesignValidationError
from mcms_design.validators.base import BaseValidator


class IntegerValidator(BaseValidator[int]):
    """
    Validates numeric values.
    """

    @classmethod
    def validate(
        cls,
        value: int,
    ) -> None:
        if not isinstance(value, int):
            raise DesignValidationError(
                "Value must be an integer number."
            )

        if isinstance(value, bool):
            raise DesignValidationError(
                "Boolean values are not valid numbers."
            )