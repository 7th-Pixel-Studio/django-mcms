"""
Small component.

This module defines the built-in MCMS Small component.

The Span component represents inline container element
for showing small portions of text
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


SPAN = Component(
    metadata=ComponentMetadata(
        identifier="span",
        label="Span",
        description="Small Portion of Text.",
        category="content",
    ),
    html_tag="span",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Span"
        ),
    },
    content_field="content",
)