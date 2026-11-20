"""
Break component.

This module defines the built-in MCMS Break component.

The Break component represents a line break in textual content.

The HTML ``br`` element is a void element and therefore has no
content field or child content.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


BREAK = Component(
    metadata=ComponentMetadata(
        identifier="break",
        label="Line Break",
        description="A line break in textual content.",
        category="content",
    ),
    html_tag="br",
)
