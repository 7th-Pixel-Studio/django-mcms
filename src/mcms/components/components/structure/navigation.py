"""
Navigation component.

This module defines the built-in MCMS Navigation component.

The Navigation component represents a section of a page containing
navigation links.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

NAVIGATION = Component(
    metadata=ComponentMetadata(
        identifier="navigation",
        label="Navigation",
        description="A section containing navigation links.",
        category="structure",
    ),
    html_tag="nav",
)
