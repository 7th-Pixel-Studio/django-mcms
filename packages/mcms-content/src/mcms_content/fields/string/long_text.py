"""
Long text field implementation.
"""

from typing import ClassVar

from mcms_content.fields.string.base import BaseStringField
from mcms_content.fields.base import FieldDefinition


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
        return "longtext"
