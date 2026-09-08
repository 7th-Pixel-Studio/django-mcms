"""
Strong component.

This module defines the built-in MCMS Strong component.

The Strong component represents content that has strong importance.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


STRONG = Component(
    metadata=ComponentMetadata(
        identifier="strong",
        label="Strong",
        description="Content with strong importance.",
        category="content",
    ),
    html_tag="strong",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Strong"
        ),
    },
    content_field="content",
)