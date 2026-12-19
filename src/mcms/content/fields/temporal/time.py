"""
Time field implementation.
"""

from __future__ import annotations

from datetime import time
from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.temporal.base import BaseTemporalField


class TimeField(BaseTemporalField[time]):
    """
    Field representing a time of day.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="time",
        type_name="Time",
        python_type=time,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="time",
        description="Time of day.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor\'s name for the value type."""
        return "time"

    def to_python(
        self,
        value: Any,
    ) -> time | None:
        """
        Convert a value to a Python ``time``.
        """
        if value is None:
            return None

        if isinstance(value, time):
            return value

        if isinstance(value, str):
            try:
                return time.fromisoformat(value)
            except ValueError as exc:
                raise FieldValidationError(
                    f"'{self.name}' must be a valid ISO time."
                ) from exc

        raise FieldValidationError(f"'{self.name}' must be a valid time.")
