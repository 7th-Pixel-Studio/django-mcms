from mcms_design.exceptions import DesignValidationError

from mcms_design.validators.base import BaseValidator


class ColorValidator(
    BaseValidator[str],
):
    """
    Validates colour values.
    """

    @classmethod
    def validate(
        cls,
        value: str,
    ) -> None:

        if not isinstance(value, str):
            raise DesignValidationError(
                "Color value must be a string."
            )

        if not value:
            raise DesignValidationError(
                "Color value cannot be empty."
            )