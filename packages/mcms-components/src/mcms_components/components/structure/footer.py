"""
Footer component.

This module defines the built-in MCMS Footer component.

The Footer component represents footer content for a page or section.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


FOOTER = Component(
    metadata=ComponentMetadata(
        identifier="footer",
        label="Footer",
        description="Footer content for a page or section.",
        category="structure",
    ),
    html_tag="footer",
)
