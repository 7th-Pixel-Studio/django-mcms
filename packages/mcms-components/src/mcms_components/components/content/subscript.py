"""
Subscript component.

This module defines the built-in MCMS Subscript component.

The Subscript component represents text that should be displayed as
subscript.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


SUBSCRIPT = Component(
    metadata=ComponentMetadata(
        identifier="subscript",
        label="Subscript",
        description="Text displayed as subscript.",
        category="content",
    ),
    html_tag="sub",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Subscript"
        ),
    },
    content_field="content",
)