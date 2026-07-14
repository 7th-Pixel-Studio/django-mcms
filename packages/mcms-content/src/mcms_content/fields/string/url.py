"""
URL field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.string.base import BaseStringField

from django.core.exceptions import ValidationError
from mcms_content.exceptions import FieldValidationError

from django.core.validators import URLValidator

class URLField(BaseStringField):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="url",
        type_name="URL",
        python_type=str,
        searchable=True,
        sortable=False,
        filterable=True,
        widget="url",
        description="Uniform Resource Locator.",
    )

    def _validate(self, value):
        """Validates the url"""
        super()._validate(value)

        try:
            if value == "" and self.allow_blank:
                return
            validator = URLValidator()
            validator(value)
        except ValidationError as exc:
            raise FieldValidationError(
                f"'{self.name}' must be a valid url."
            ) from exc

