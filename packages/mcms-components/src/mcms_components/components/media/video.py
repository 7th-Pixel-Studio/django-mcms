"""
Video component.

This module defines the built-in MCMS Video component.

The Video component represents an HTML ``video`` element. The media
source is supplied through the ``src`` field, while optional fields
control standard HTML video behaviour.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import BooleanField, TextField


VIDEO = Component(
    metadata=ComponentMetadata(
        identifier="video",
        label="Video",
        description="A video media element.",
        category="media",
    ),
    html_tag="video",
    fields={
        "src": TextField(
            name="src",
            required=True,
            default=""
        ),
        "controls": BooleanField(
            name="controls",
            default=True,
        ),
        "autoplay": BooleanField(
            name="autoplay",
            default=False,
        ),
        "loop": BooleanField(
            name="loop",
            default=False,
        ),
        "muted": BooleanField(
            name="muted",
            default=False,
        ),
        "poster": TextField(
            name="poster",
            required=False,
        ),
    },
    attribute_fields={
        "src": "src",
        "controls": "controls",
        "autoplay": "autoplay",
        "loop": "loop",
        "muted": "muted",
        "poster": "poster",
    },
)