"""
Mark component.

This module defines the built-in MCMS Mark component.

The Mark component represents text that is highlighted or marked for
reference.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

MARK = Component(
    metadata=ComponentMetadata(
        identifier="mark",
        label="Mark",
        description="Highlighted or marked text.",
        category="content",
    ),
    html_tag="mark",
    fields={
        "content": TextField(name="content", required=True, default="Mark"),
    },
    content_field="content",
)
