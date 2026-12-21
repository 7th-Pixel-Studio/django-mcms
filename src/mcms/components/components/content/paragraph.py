"""
Paragraph component.

This module defines the built-in MCMS Paragraph component.

The Paragraph component represents a semantic HTML ``p`` element and
uses its ``value`` field as the textual content of the element.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.long_text import LongTextField

PARAGRAPH = Component(
    metadata=ComponentMetadata(
        identifier="paragraph",
        label="Paragraph",
        description="A paragraph of textual content.",
        category="content",
        variants=("lead", "muted"),
    ),
    html_tag="p",
    fields={
        "content": LongTextField(name="content", required=True, default="Paragraph"),
    },
    content_field="content",
)
