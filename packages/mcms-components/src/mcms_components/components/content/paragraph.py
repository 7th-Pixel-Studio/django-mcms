"""
Paragraph component.

This module defines the built-in MCMS Paragraph component.

The Paragraph component represents a semantic HTML ``p`` element and
uses its ``value`` field as the textual content of the element.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import LongTextField


PARAGRAPH = Component(
    metadata=ComponentMetadata(
        identifier="paragraph",
        label="Paragraph",
        description="A paragraph of textual content.",
        category="content",
    ),
    html_tag="p",
    fields={
        "content": LongTextField(
            name="content",
            required=True,
            default="Paragraph"
        ),
    },
    content_field="content",
)