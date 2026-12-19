"""
Boolean field implementation.
"""

from __future__ import annotations

from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field, FieldDefinition


class BooleanField(Field):
    """
    Field representing a boolean value.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="boolean",
        type_name="Boolean",
        python_type=bool,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="checkbox",
        description="Boolean value.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "boolean"

    def to_python(
        self,
        value: Any,
    ) -> bool | None:
        """
        Convert a value to a boolean.
        """
        if value is None:
            return None

        if isinstance(value, bool):
            return value

        if isinstance(value, int):
            return bool(value)

        if isinstance(value, str):
            value = value.strip().lower()

            if value in {
                "true",
                "1",
                "yes",
                "on",
            }:
                return True

            if value in {
                "false",
                "0",
                "no",
                "off",
            }:
                return False

        raise FieldValidationError(
            f"'{self.name}' could not be converted to a boolean."
        )

    def to_js(self, value: Any) -> bool | None:
        """Return the value as a boolean (``None`` stays ``None``)."""
        return self.to_python(value)
