"""
Deleted component.

This module defines the built-in MCMS Deleted component.

The Deleted component represents content that has been removed from
the document.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


DELETED = Component(
    metadata=ComponentMetadata(
        identifier="deleted",
        label="Deleted",
        description="Content that has been removed from the document.",
        category="content",
    ),
    html_tag="del",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Deleted"
        ),
    },
    content_field="content",
)