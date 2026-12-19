"""
Emphasis component.

This module defines the built-in MCMS Emphasis component.

The Emphasis component represents content that should receive
emphasis.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

EMPHASIS = Component(
    metadata=ComponentMetadata(
        identifier="emphasis",
        label="Emphasis",
        description="Content that should receive emphasis.",
        category="content",
    ),
    html_tag="em",
    fields={
        "content": TextField(name="content", required=True, default="Emphasis"),
    },
    content_field="content",
)
