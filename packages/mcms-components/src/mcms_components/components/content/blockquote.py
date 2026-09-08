"""
Blockquote component.

This module defines the built-in MCMS Blockquote component.

The Blockquote component represents a quotation from another source.
Its ``value`` field provides the textual content of the quotation.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import LongTextField


BLOCKQUOTE = Component(
    metadata=ComponentMetadata(
        identifier="blockquote",
        label="Blockquote",
        description="A quotation from another source.",
        category="content",
    ),
    html_tag="blockquote",
    fields={
        "content": LongTextField(
            name="content",
            required=True,
            default="Blockquote"
        ),
    },
    content_field="content",
)