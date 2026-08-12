from mcms_design.exceptions import DesignValidationError
from mcms_design.validators.base import BaseValidator


class ShadowValidator(BaseValidator[str]):
    """
    Validates shadow values.
    """

    @classmethod
    def validate(
        cls,
        value: str,
    ) -> None:
        if not isinstance(value, str):
            raise DesignValidationError(
                "Value must be a shadow."
            )