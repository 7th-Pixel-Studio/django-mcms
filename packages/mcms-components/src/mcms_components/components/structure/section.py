"""
Section component.

This module defines the built-in MCMS Section component.

The Section component represents a thematic section of a document.
Its contents are represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


SECTION = Component(
    metadata=ComponentMetadata(
        identifier="section",
        label="Section",
        description="A thematic section of a document.",
        category="structure",
    ),
    html_tag="section",
)
