"""
Inserted component.

This module defines the built-in MCMS Inserted component.

The Inserted component represents content that has been added to the
document.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


INSERTED = Component(
    metadata=ComponentMetadata(
        identifier="inserted",
        label="Inserted",
        description="Content that has been added to the document.",
        category="content",
    ),
    html_tag="ins",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Inserted"
        ),
    },
    content_field="content",
)