"""
Code component.

This module defines the built-in MCMS Code component.

The Code component represents an inline fragment of computer code.
Its ``value`` field provides the code content.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.code import CodeField
from mcms.content.fields.string.text import TextField

CODE = Component(
    metadata=ComponentMetadata(
        identifier="code",
        label="Code",
        description="An inline fragment of computer code.",
        category="content",
    ),
    html_tag="code",
    fields={
        "content": CodeField(name="content", required=True, default="Code"),
        "language": TextField(name="language", required=False, default="HTML"),
    },
    attribute_fields={
        "language": "language",
    },
    content_field="content",
)
