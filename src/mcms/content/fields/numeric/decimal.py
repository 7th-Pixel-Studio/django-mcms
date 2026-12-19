"""
Decimal field implementation.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.numeric.base import BaseNumericField


class DecimalField(BaseNumericField):
    """
    Field representing Decimal Content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="decimal",
        type_name="Decimal",
        python_type=Decimal,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="number",
        description="Fixed-precision decimal number.",
    )

    converter = Decimal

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
        maximum: int | float | None = None,
        max_digits: int | None = None,
        decimal_places: int | None = None,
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
            maximum=maximum,
            minimum=minimum,
        )

        self.max_digits = max_digits
        self.decimal_places = decimal_places

    def _validate(self, value: Any) -> None:
        """Check the range, then the digits and decimal places."""
        super()._validate(value)

        if value is None or (isinstance(value, str) and value.startswith("--")):
            return

        number: Decimal = self.to_python(value)
        _sign, digits, exponent = number.as_tuple()
        if not number.is_finite() or not isinstance(exponent, int):
            raise FieldValidationError(f"'{self.name}' must be a finite number.")

        decimal_places = max(-exponent, 0)
        total_digits = len(digits)
        whole_digits = total_digits - decimal_places

        if self.max_digits is not None and total_digits > self.max_digits:
            raise FieldValidationError(
                f"'{self.name}' exceeds {self.max_digits} total digits."
            )

        if self.decimal_places is not None and decimal_places > self.decimal_places:
            raise FieldValidationError(
                f"'{self.name}' exceeds {self.decimal_places} decimal places."
            )

        if (self.max_digits is not None and self.decimal_places is not None) and (
            whole_digits + self.decimal_places
        ) > self.max_digits:
            raise FieldValidationError(
                f"'{self.name}' has more whole digits than allowed. "
                f"Only {self.max_digits - whole_digits} are allowed"
            )
