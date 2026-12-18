"""
Text field implementation.
"""

from __future__ import annotations

from html import escape
from typing import Any

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field


class BaseStringField(Field):
    """
    Field representing textual content.
    """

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
    ) -> None:
        """
        Initialise a text field.
        """
        super().__init__(
            name=name,
            label=label,
            required=required,
            default=default,
            unique=unique,
            help_text=help_text,
        )

        self.max_length = max_length
        self.min_length = min_length
        self.strip = strip
        self.allow_blank = allow_blank

    def to_python(
        self,
        value: Any,
    ) -> str | None:
        """
        Convert a value to a string.
        """
        if value is None:
            return None

        text = str(value)
        return text.strip() if self.strip else text

    def to_js(self, value: Any) -> str | None:
        """Return the value as HTML-escaped text (``None`` stays ``None``)."""
        python_val = self.to_python(value)
        if python_val is None:
            return None
        return escape(python_val, quote=True)

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "string"

    def _validate(
        self,
        value: Any,
    ) -> None:
        """
        Validate text input.
        """

        value = self.to_python(value)
        if value is None:
            return

        if not self.allow_blank and value == "":
            raise FieldValidationError(f"'{self.name}' cannot be blank.")

        if len(value) < self.min_length:
            raise FieldValidationError(
                f"'{self.name}' must contain at least {self.min_length} characters."
            )

        if self.max_length is not None and len(value) > self.max_length:
            raise FieldValidationError(
                f"'{self.name}' exceeds the maximum length of {self.max_length}."
            )
