"""
Code component.

This module defines the built-in MCMS Code component.

The Code component represents an inline fragment of computer code.
Its ``value`` field provides the code content.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import CodeField


CODE = Component(
    metadata=ComponentMetadata(
        identifier="code",
        label="Code",
        description="An inline fragment of computer code.",
        category="content",
    ),
    html_tag="code",
    fields={
        "content": CodeField(
            name="content",
            required=True,
            default="Code"
        ),
    },
    content_field="content",
)