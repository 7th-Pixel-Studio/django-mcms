"""
Legend component.

This module defines the built-in MCMS Legend component.

The Legend component represents the caption for a Fieldset element.
Its textual content is provided through the ``value`` content field.

A Legend is normally used as a child of a Fieldset component.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

LEGEND = Component(
    metadata=ComponentMetadata(
        identifier="legend",
        label="Legend",
        description="A caption for a fieldset.",
        category="form",
    ),
    html_tag="legend",
    fields={
        "content": TextField(name="content", required=True, default="Legend"),
    },
    content_field="content",
)
