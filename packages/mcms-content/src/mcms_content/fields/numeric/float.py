"""
Float field implementation.
"""

from typing import ClassVar

from mcms_content.fields.base import FieldDefinition

from mcms_content.fields.numeric.base import BaseNumericField


class FloatField(BaseNumericField):
    """
    Field representing Float Content.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="float",
        type_name="Float",
        python_type=float,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="number",
        description="Floating-point number.",
    )

    converter = float
