"""
Text field implementation.
"""

from typing import Any, ClassVar

from mcms_content.exceptions import FieldValidationError

from .base import Field, FieldDefinition


class TextField(Field):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="text",
        type_name="Text",
        python_type=str,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="text",
        description="Single-line textual content.",
    )

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        default: str | None = None,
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

        value = str(value)

        if self.strip:
            value = value.strip()

        return value

    def _validate(
        self,
        value: Any,
    ) -> None:
        """
        Validate text input.
        """

        if value is None:
            return

        value = self.to_python(value)

        if not self.allow_blank and value == "":
            raise FieldValidationError(
                f"'{self.name}' cannot be blank."
            )

        if len(value) < self.min_length:
            raise FieldValidationError(
                f"'{self.name}' must contain at least "
                f"{self.min_length} characters."
            )

        if (
            self.max_length is not None
            and len(value) > self.max_length
        ):
            raise FieldValidationError(
                f"'{self.name}' exceeds the maximum "
                f"length of {self.max_length}."
            )