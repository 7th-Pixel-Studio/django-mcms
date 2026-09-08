"""
Superscript component.

This module defines the built-in MCMS Superscript component.

The Superscript component represents text that should be displayed as
superscript.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


SUPERSCRIPT = Component(
    metadata=ComponentMetadata(
        identifier="superscript",
        label="Superscript",
        description="Text displayed as superscript.",
        category="content",
    ),
    html_tag="sup",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Superscript"
        ),
    },
    content_field="content",
)