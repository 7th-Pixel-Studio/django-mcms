"""Tooltip component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

TOOLTIP = Component(
    metadata=ComponentMetadata(
        identifier="tooltip",
        label="Tooltip",
        description="An element with a native browser tooltip.",
        category="display",
    ),
    html_tag="span",
    fields={
        "title": TextField(
            name="title",
            required=True,
        ),
        "content": TextField(
            name="content",
            required=False,
            default="Badge",
        ),
    },
    attribute_fields={
        "title": "title",
    },
    content_field="content",
)
