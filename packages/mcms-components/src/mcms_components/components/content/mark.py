"""
Mark component.

This module defines the built-in MCMS Mark component.

The Mark component represents text that is highlighted or marked for
reference.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


MARK = Component(
    metadata=ComponentMetadata(
        identifier="mark",
        label="Mark",
        description="Highlighted or marked text.",
        category="content",
    ),
    html_tag="mark",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Mark"
        ),
    },
    content_field="content",
)