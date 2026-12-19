"""
RichText field implementation.
"""

from __future__ import annotations

from typing import ClassVar

from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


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
        """The editor\'s name for the value type."""
        return "richtext"
