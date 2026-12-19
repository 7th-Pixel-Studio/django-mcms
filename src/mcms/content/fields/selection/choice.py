"""
Choice field implementation.
"""

from __future__ import annotations

from typing import Any, ClassVar

from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.selection.base import BaseSelectionField


class ChoiceField[T](BaseSelectionField[T]):
    """
    Field representing a single selectable value.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="choice",
        type_name="Choice",
        python_type=object,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="select",
        description="Single selectable value.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "choice"

    def to_python(
        self,
        value: Any,
    ) -> T | None:
        """
        Convert a value into the field's Python representation.
        """

        if value is None:
            return None

        converted: T = value
        return converted
