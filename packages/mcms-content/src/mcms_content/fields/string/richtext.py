"""
RichText field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.string.base import BaseStringField

class RichTextField(BaseStringField):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="rich_text",
        type_name="Rich Text",
        python_type=str,
        searchable=True,
        sortable=False,
        filterable=True,
        widget="richtext",
        description="Rich formatted text.",
    )

    @staticmethod
    def datatype() -> str:
        return "richtext"

