"""
Numeric field implementation.
"""

from __future__ import annotations

from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field


class BaseNumericField(Field):
    """
    Field representing numeric content.
    """

    #: Converts a value to the field's number type (``int``, ``float``, ``Decimal``).
    converter: ClassVar[type]

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        default: object = None,
        unique: bool = False,
        help_text: str = "",
        minimum: int | float | None = None,
        maximum: int | float | None = None,
    ) -> None:
        """
        Initialise a numeric field.
        """
        super().__init__(
            name=name,
            label=label,
            required=required,
            default=default,
            unique=unique,
            help_text=help_text,
        )

        self.minimum = minimum
        self.maximum = maximum

    def to_python(
        self,
        value: Any,
    ) -> Any:
        """
        Convert a value to the field's number type (``None`` stays ``None``).

        Raises
        ------
        FieldValidationError
            If the value is not a number of that type.
        """
        if value is None:
            return None

        try:
            return self.converter(value)
        except (TypeError, ValueError, ArithmeticError) as error:
            raise FieldValidationError(
                f"'{self.name}': {value!r} is not a valid {self.converter.__name__}."
            ) from error

    def _validate(
        self,
        value: Any,
    ) -> None:
        """
        Validate numeric input.
        """

        if value is None:
            return

        if type(value) is str and value.startswith("--") and value.endswith("--"):
            return

        value = self.to_python(value)

        if self.minimum is not None:
            if value < self.minimum:
                raise FieldValidationError(
                    f"'{self.name}' must be greater or equal to {self.minimum}"
                )

        if self.maximum is not None and value > self.maximum:
            raise FieldValidationError(
                f"'{self.name}' exceeds maximum value of {self.maximum}."
            )

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "number"
