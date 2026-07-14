"""
Code field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.string.base import BaseStringField

class CodeField(BaseStringField):
    """
    Field representing textual content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="code",
        type_name="Code",
        python_type=str,
        searchable=True,
        sortable=False,
        filterable=False,
        widget="code",
        description="Source code.",
    )

