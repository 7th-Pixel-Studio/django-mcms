"""
Text field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.string.base import BaseStringField


class TextField(BaseStringField):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="text",
        type_name="Text",
        python_type=str,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="text",
        description="Single-line textual content.",
    )
