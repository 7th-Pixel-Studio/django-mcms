"""Base class of the date and time fields."""

from __future__ import annotations

from datetime import date, time
from typing import Any

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field


class BaseTemporalField[T: date | time](Field):
    """
    Base class for temporal field types (dates, times, date-times).

    ``minimum`` and ``maximum`` bound the accepted values.
    """

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        unique: bool = False,
        default: T | None = None,
        help_text: str = "",
        minimum: T | None = None,
        maximum: T | None = None,
    ) -> None:
        """Initialise the field; ``minimum`` and ``maximum`` are optional bounds."""
        super().__init__(
            name=name,
            label=label,
            required=required,
            unique=unique,
            default=default,
            help_text=help_text,
        )

        self.minimum = minimum
        self.maximum = maximum

    def _validate(self, value: Any) -> None:
        """
        Validate temporal range.
        """
        if value is None or isinstance(value, str):
            # Optional and empty, or a data expression (checked when rendered).
            return

        if self.minimum is not None and value < self.minimum:
            raise FieldValidationError(
                f"'{self.name}' must not be before {self.minimum}."
            )

        if self.maximum is not None and value > self.maximum:
            raise FieldValidationError(
                f"'{self.name}' must not be after {self.maximum}."
            )
