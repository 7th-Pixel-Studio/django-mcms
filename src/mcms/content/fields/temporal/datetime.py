"""
DateTime field implementation.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.temporal.base import BaseTemporalField


class DateTimeField(BaseTemporalField[datetime]):
    """
    Field representing a date and time.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="datetime",
        type_name="DateTime",
        python_type=datetime,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="datetime-local",
        description="Date and time.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor\'s name for the value type."""
        return "datetime"

    def to_python(
        self,
        value: Any,
    ) -> datetime | None:
        """
        Convert a value to a datetime.
        """
        if value is None:
            return None

        if isinstance(value, datetime):
            return value

        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as exc:
                raise FieldValidationError(
                    f"'{self.name}' must be a valid ISO datetime."
                ) from exc

        raise FieldValidationError(f"'{self.name}' must be a valid datetime.")
