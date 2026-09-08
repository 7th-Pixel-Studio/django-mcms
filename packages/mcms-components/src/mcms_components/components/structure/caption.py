"""
Caption component.

This module defines the built-in MCMS Caption component.

The Caption component represents a title or description associated
with a table.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


CAPTION = Component(
    metadata=ComponentMetadata(
        identifier="caption",
        label="Caption",
        description="A caption describing a table.",
        category="content",
    ),
    html_tag="caption",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="caption"
        ),
    },
    content_field="content",
)