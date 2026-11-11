"""
Numeric field implementation.
"""

from typing import Any, ClassVar

from mcms_content.exceptions import FieldValidationError

from mcms_content.fields.base import Field


class BaseNumericField(Field):
    """
    Field representing numeric content.
    """

    converter: ClassVar[type]

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        default: str | None = None,
        unique: bool = False,
        help_text: str = "",
        minimum: int | float | None = None,
        maximum: int | float | None = None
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
    ) -> str | None:
        """
        Convert a value to a number.
        """
        if value is None:
            return None

        try:
            value = self.converter(value)
        except:
                raise FieldValidationError (f"{value} should be of type {self.converter}")

        return value

    def _validate(
        self,
        value: Any,
    ) -> None:
        """
        Validate numeric input.
        """

        if value is None:
            return

        if type(value) == str and value.startswith("--") and value.endswith("--"):
            return

        value = self.to_python(value)

        if self.minimum is not None:
            if value < self.minimum:
                raise FieldValidationError(
                    f"'{self.name}' must be greater or equal to "
                    f"{self.minimum}"
                )

        if (
            self.maximum is not None
            and value > self.maximum
        ):
            raise FieldValidationError(
                f"'{self.name}' exceeds maximum value of "
                f"{self.maximum}."
            )

    @staticmethod
    def datatype() -> str:
        return "number"