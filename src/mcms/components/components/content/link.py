"""
Link component.

This module defines the built-in MCMS Link component.

The Link component represents an HTML hyperlink. It uses the ``href``
field to populate the HTML ``href`` attribute and the ``label`` field
as the textual content of the element.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField
from mcms.content.fields.string.url import URLField

LINK = Component(
    metadata=ComponentMetadata(
        identifier="link",
        label="Link",
        description="A hyperlink to another resource.",
        category="content",
        variants=("button", "subtle"),
    ),
    html_tag="a",
    fields={
        "href": URLField(
            name="href", required=True, allow_relative_urls=True, default="#"
        ),
        "content": TextField(name="content", required=True, default="Link"),
    },
    attribute_fields={
        "href": "href",
    },
    content_field="content",
)
