"""
Text component.

This module defines the built-in MCMS Text component.

The Text component represents textual content without introducing an
HTML element of its own. It therefore acts as a fragment in the render
tree.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields.string.text import TextField


TEXT = Component(
    metadata=ComponentMetadata(
        identifier="text",
        label="Text",
        description="Plain textual content.",
        category="content",
    ),
    html_tag=None,
    fields={
        "content": TextField(
            name="content",
            required=True,
            allow_blank=True,
            default="Text"
        ),
    },
    content_field="content",
)