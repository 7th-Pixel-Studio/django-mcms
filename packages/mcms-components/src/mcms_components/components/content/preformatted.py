"""
Preformatted component.

This module defines the built-in MCMS Preformatted component.

The Preformatted component represents preformatted text whose
whitespace and line breaks should be preserved by the renderer.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


PREFORMATTED = Component(
    metadata=ComponentMetadata(
        identifier="preformatted",
        label="Preformatted",
        description="Preformatted text with preserved whitespace.",
        category="content",
    ),
    html_tag="pre",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="PreFormatted"
        ),
    },
    content_field="content",
)