"""
Header component.

This module defines the built-in MCMS Header component.

The Header component represents introductory content for a page or
section.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


HEADER = Component(
    metadata=ComponentMetadata(
        identifier="header",
        label="Header",
        description="Introductory content for a page or section.",
        category="structure",
    ),
    html_tag="header",
)
