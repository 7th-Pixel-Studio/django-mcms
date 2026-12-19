"""
Figcaption component.

This module defines the built-in MCMS Figcaption component.

The Figcaption component represents a caption for the contents of a
Figure component.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

FIGCAPTION = Component(
    metadata=ComponentMetadata(
        identifier="figcaption",
        label="Figure Caption",
        description="A caption describing the contents of a figure.",
        category="content",
    ),
    html_tag="figcaption",
    fields={
        "content": TextField(name="content", required=True, default="FigCaption"),
    },
    content_field="content",
)
