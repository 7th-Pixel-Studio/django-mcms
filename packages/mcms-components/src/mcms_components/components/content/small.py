"""
Small component.

This module defines the built-in MCMS Small component.

The Small component represents side comments, fine print, or other
text that should be presented at a smaller scale.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


SMALL = Component(
    metadata=ComponentMetadata(
        identifier="small",
        label="Small",
        description="Side comments or fine print.",
        category="content",
    ),
    html_tag="small",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Small"
        ),
    },
    content_field="content",
)