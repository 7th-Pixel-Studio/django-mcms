"""
Blockquote component.

This module defines the built-in MCMS Blockquote component.

The Blockquote component represents a quotation from another source.
Its ``value`` field provides the textual content of the quotation.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.long_text import LongTextField

BLOCKQUOTE = Component(
    metadata=ComponentMetadata(
        identifier="blockquote",
        label="Blockquote",
        description="A quotation from another source.",
        category="content",
    ),
    html_tag="blockquote",
    fields={
        "content": LongTextField(name="content", required=True, default="Blockquote"),
    },
    content_field="content",
)
