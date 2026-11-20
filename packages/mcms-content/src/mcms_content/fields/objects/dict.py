"""
Dictionary field implementation.
"""

from typing import ClassVar, Any

from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.base import Field


class DictField(Field):
    """
    Field representing dictionary/object content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="dict",
        type_name="Dictionary",
        python_type=dict,
        searchable=False,
        sortable=False,
        filterable=False,
        widget="object",
        description="Structured key-value data.",
    )

    @staticmethod
    def datatype() -> str:
        return "dict"

    def _validate(
        self,
        value: Any,
    ) -> None:
        if not isinstance(value, dict):
            # _validate_type() already handles this.
            return
