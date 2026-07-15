from mcms_design.exceptions import DesignValidationError
from mcms_design.validators.base import BaseValidator
from mcms_design.validators.identifier import IdentifierValidator


class TokenReferenceValidator(
    BaseValidator[str],
):

    @classmethod
    def validate(
        cls,
        value: str,
    ) -> None:

        if not isinstance(value, str):
            raise DesignValidationError(
                "Token identifier must be a string."
            )

        if not value:
            raise DesignValidationError(
                "Token identifier cannot be empty."
            )

        if value != value.strip():
            raise DesignValidationError(
                "Token identifier cannot contain leading or trailing whitespace."
            )

        if value.startswith("."):
            raise DesignValidationError(
                "Token identifier cannot start with '.'."
            )

        if value.endswith("."):
            raise DesignValidationError(
                "Token identifier cannot end with '.'."
            )

        if ".." in value:
            raise DesignValidationError(
                "Token identifier cannot contain consecutive dots."
            )

        IdentifierValidator.validate_dotted_identifier(
            value
        )