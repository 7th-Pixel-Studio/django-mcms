"""
Audio component.

This module defines the built-in MCMS Audio component.

The Audio component represents an HTML ``audio`` element. The media
source is supplied through the ``src`` field, while optional fields
control standard HTML audio behaviour.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import BooleanField, TextField


AUDIO = Component(
    metadata=ComponentMetadata(
        identifier="audio",
        label="Audio",
        description="An audio media element.",
        category="media",
    ),
    html_tag="audio",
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
    },
    attribute_fields={
        "src": "src",
        "controls": "controls",
        "autoplay": "autoplay",
        "loop": "loop",
        "muted": "muted",
    },
)