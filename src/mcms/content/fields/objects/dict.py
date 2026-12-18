"""
Dictionary field implementation.
"""

from __future__ import annotations

from typing import ClassVar

from mcms.content.fields.base import Field, FieldDefinition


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
        """The editor's name for the value type."""
        return "dict"
