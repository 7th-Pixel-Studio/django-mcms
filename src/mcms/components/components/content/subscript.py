"""
Subscript component.

This module defines the built-in MCMS Subscript component.

The Subscript component represents text that should be displayed as
subscript.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

SUBSCRIPT = Component(
    metadata=ComponentMetadata(
        identifier="subscript",
        label="Subscript",
        description="Text displayed as subscript.",
        category="content",
    ),
    html_tag="sub",
    fields={
        "content": TextField(name="content", required=True, default="Subscript"),
    },
    content_field="content",
)
