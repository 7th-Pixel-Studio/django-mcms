"""Token reference (mcms.design.validators)."""

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator
from mcms.design.validators.identifier import IdentifierValidator


class TokenReferenceValidator(
    BaseValidator[str],
):
    """Token reference validator."""

    @classmethod
    def validate(
        cls,
        value: str,
    ) -> None:
        """Raise ``DesignValidationError`` unless the value is valid."""

        if not isinstance(value, str):
            raise DesignValidationError("Token identifier must be a string.")

        if not value:
            raise DesignValidationError("Token identifier cannot be empty.")

        if value != value.strip():
            raise DesignValidationError(
                "Token identifier cannot contain leading or trailing whitespace."
            )

        if value.startswith("."):
            raise DesignValidationError("Token identifier cannot start with '.'.")

        if value.endswith("."):
            raise DesignValidationError("Token identifier cannot end with '.'.")

        if ".." in value:
            raise DesignValidationError(
                "Token identifier cannot contain consecutive dots."
            )

        IdentifierValidator.validate_dotted_identifier(value)
