"""
Choice field implementation.
"""

from typing import Any, ClassVar, Generic, TypeVar

from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.selection.base import BaseSelectionField


T = TypeVar("T")


class ChoiceField(
    BaseSelectionField[T],
    Generic[T],
):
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

        return value
