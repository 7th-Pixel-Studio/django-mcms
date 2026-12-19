"""
Deleted component.

This module defines the built-in MCMS Deleted component.

The Deleted component represents content that has been removed from
the document.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

DELETED = Component(
    metadata=ComponentMetadata(
        identifier="deleted",
        label="Deleted",
        description="Content that has been removed from the document.",
        category="content",
    ),
    html_tag="del",
    fields={
        "content": TextField(name="content", required=True, default="Deleted"),
    },
    content_field="content",
)
