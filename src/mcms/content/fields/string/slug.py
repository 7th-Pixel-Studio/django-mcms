"""
Slug field implementation.
"""

from typing import ClassVar

from django.core.exceptions import ValidationError
from django.core.validators import validate_slug

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


class SlugField(BaseStringField):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="slug",
        type_name="Slug",
        python_type=str,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="slug",
        description="URL-friendly identifier.",
    )

    def _validate(self, value):
        """Validates the slug"""
        super()._validate(value)

        try:
            if value == "" and self.allow_blank:
                return
            validate_slug(value)
        except ValidationError as exc:
            raise FieldValidationError(f"'{self.name}' must be a valid slug.") from exc
