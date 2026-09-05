"""
Email field implementation.
"""

from typing import ClassVar

from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from mcms_content.exceptions import FieldValidationError

from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.string.base import BaseStringField


class EmailField(BaseStringField):
    """
    Field representing an email address.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="email",
        type_name="Email",
        python_type=str,
        searchable=True,
        sortable=False,
        filterable=True,
        widget="email",
        description="Email address.",
    )

    @staticmethod
    def datatype() -> str:
        return "email"

    def _validate(
        self,
        value: str,
    ) -> None:
        """
        Validate an email address.
        """
        super()._validate(value)

        try:
            if value == "" and self.allow_blank:
                return
            validate_email(value)
        except ValidationError as exc:
            raise FieldValidationError(
                f"'{self.name}' must be a valid email address."
            ) from exc
