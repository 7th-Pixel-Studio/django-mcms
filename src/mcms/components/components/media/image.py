"""
Image component.

This module defines the built-in MCMS Image component.

The Image component represents an HTML ``img`` element. It uses
component fields to provide the image source and alternative text,
which are mapped directly to HTML attributes.

The component does not have a content field or child components because
``img`` is a void HTML element.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

IMAGE = Component(
    metadata=ComponentMetadata(
        identifier="image",
        label="Image",
        description="An image displayed as part of the content.",
        category="media",
    ),
    html_tag="img",
    fields={
        "src": TextField(name="src", required=True, default=""),
        "alt": TextField(name="alt", required=True, default=""),
        "loading": TextField(name="loading", required=False, default="lazy"),
    },
    attribute_fields={
        "src": "src",
        "alt": "alt",
        "loading": "loading",
    },
)
