"""
Section component.

This module defines the built-in MCMS Section component.

The Section component represents a thematic section of a document.
Its contents are represented by child RenderNodes.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

SECTION = Component(
    metadata=ComponentMetadata(
        identifier="section",
        label="Section",
        description="A thematic section of a document.",
        category="structure",
        variants=("alt", "inverse", "hero"),
    ),
    html_tag="section",
)
