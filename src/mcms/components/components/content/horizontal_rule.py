"""
Horizontal rule component.

This module defines the built-in MCMS HorizontalRule component.

The HorizontalRule component represents a thematic break between
sections of content.

The HTML ``hr`` element is a void element and therefore has no
content field or child content.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

HORIZONTAL_RULE = Component(
    metadata=ComponentMetadata(
        identifier="horizontal_rule",
        label="Horizontal Rule",
        description="A thematic break between sections of content.",
        category="content",
    ),
    html_tag="hr",
)
