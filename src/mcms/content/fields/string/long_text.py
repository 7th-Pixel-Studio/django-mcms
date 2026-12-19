"""
Long text field implementation.
"""

from __future__ import annotations

from typing import ClassVar

from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


class LongTextField(BaseStringField):
    """
    Field representing multi-line textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="long_text",
        type_name="Long Text",
        python_type=str,
        searchable=True,
        sortable=False,
        filterable=True,
        widget="textarea",
        description="Multi-line textual content.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor\'s name for the value type."""
        return "longtext"
