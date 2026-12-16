"""
Superscript component.

This module defines the built-in MCMS Superscript component.

The Superscript component represents text that should be displayed as
superscript.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

SUPERSCRIPT = Component(
    metadata=ComponentMetadata(
        identifier="superscript",
        label="Superscript",
        description="Text displayed as superscript.",
        category="content",
    ),
    html_tag="sup",
    fields={
        "content": TextField(name="content", required=True, default="Superscript"),
    },
    content_field="content",
)
