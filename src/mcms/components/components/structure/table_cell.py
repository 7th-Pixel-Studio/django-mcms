"""
Table cell component.

This module defines the built-in MCMS TableCell component.

The TableCell component represents a standard data cell within a
table.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

TABLE_CELL = Component(
    metadata=ComponentMetadata(
        identifier="table_cell",
        label="Table Cell",
        description="A data cell within a table.",
        category="content",
    ),
    html_tag="td",
    fields={
        "content": TextField(
            name="content",
            required=False,
            default="",
        ),
    },
    content_field="content",
)
