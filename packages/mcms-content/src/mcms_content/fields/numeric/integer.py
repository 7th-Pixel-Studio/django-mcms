"""
Integer field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.numeric.base import BaseNumericField


class IntegerField(BaseNumericField):
    """
    Field representing Integer Content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="integer",
        type_name="Integer",
        python_type=int,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="number",
        description="Integer number.",
    )

    converter = int
