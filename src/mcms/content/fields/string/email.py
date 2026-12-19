"""
Email field implementation.
"""

from __future__ import annotations

from typing import ClassVar

from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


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
        """The editor\'s name for the value type."""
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
