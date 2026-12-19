"""
Small component.

This module defines the built-in MCMS Small component.

The Span component represents inline container element
for showing small portions of text
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.long_text import LongTextField

SPAN = Component(
    metadata=ComponentMetadata(
        identifier="span",
        label="Span",
        description="Small Portion of Text.",
        category="content",
    ),
    html_tag="span",
    fields={
        "content": LongTextField(name="content", required=True, default="Span"),
    },
    content_field="content",
)
