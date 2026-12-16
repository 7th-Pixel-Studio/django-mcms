"""
Table header component.

This module defines the built-in MCMS TableHeader component.

The TableHeader component represents a header cell within a table.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

TABLE_HEADER = Component(
    metadata=ComponentMetadata(
        identifier="table_header",
        label="Table Header",
        description="A header cell within a table.",
        category="content",
    ),
    html_tag="th",
    fields={
        "content": TextField(
            name="content",
            required=False,
            default="",
        ),
    },
    content_field="content",
)
