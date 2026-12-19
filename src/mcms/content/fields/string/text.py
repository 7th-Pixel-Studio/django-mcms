"""
Text field implementation.
"""

from __future__ import annotations

from typing import ClassVar

from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField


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
