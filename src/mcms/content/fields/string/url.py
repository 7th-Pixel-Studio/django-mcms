"""
URL field implementation.
"""

from __future__ import annotations

from typing import Any, ClassVar

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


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

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        default: str | None = None,
        unique: bool = False,
        help_text: str = "",
        max_length: int | None = None,
        min_length: int = 0,
        strip: bool = True,
        allow_blank: bool = True,
        allow_relative_urls: bool = False,
    ) -> None:
        """
        Initialise a URL field.
        """
        super().__init__(
            name=name,
            label=label,
            required=required,
            default=default,
            unique=unique,
            help_text=help_text,
            max_length=max_length,
            min_length=min_length,
            strip=strip,
            allow_blank=allow_blank,
        )
        self.allow_relative_urls = allow_relative_urls

    def _validate(self, value: Any) -> None:
        """Check that the text is a valid URL (relative ones if allowed)."""
        super()._validate(value)
        if value is None or not isinstance(value, str):
            return

        try:
            if value == "" and self.allow_blank:
                return

            if self.allow_relative_urls and value.startswith("/"):
                return

            if self.allow_relative_urls and value.startswith("#"):
                return

            if self.allow_relative_urls and value.startswith("mailto:"):
                return

            validator = URLValidator()
            validator(value)
        except ValidationError as exc:
            raise FieldValidationError(f"'{self.name}' must be a valid url.") from exc
