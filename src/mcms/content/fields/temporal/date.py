"""
Date field implementation.
"""

from __future__ import annotations

from datetime import date
from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.temporal.base import BaseTemporalField


class DateField(BaseTemporalField[date]):
    """
    Field representing a calendar date.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="date",
        type_name="Date",
        python_type=date,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="date",
        description="Calendar date.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor\'s name for the value type."""
        return "date"

    def to_python(
        self,
        value: Any,
    ) -> date | None:
        """
        Convert a value to a date.
        """
        if value is None:
            return None

        if isinstance(value, date):
            return value

        if isinstance(value, str):
            try:
                return date.fromisoformat(value)
            except ValueError as exc:
                raise FieldValidationError(
                    f"'{self.name}' must be a valid ISO date."
                ) from exc

        raise FieldValidationError(f"'{self.name}' must be a valid date.")
