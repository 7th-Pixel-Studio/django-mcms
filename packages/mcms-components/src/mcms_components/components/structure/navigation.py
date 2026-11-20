"""
Navigation component.

This module defines the built-in MCMS Navigation component.

The Navigation component represents a section of a page containing
navigation links.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


NAVIGATION = Component(
    metadata=ComponentMetadata(
        identifier="navigation",
        label="Navigation",
        description="A section containing navigation links.",
        category="structure",
    ),
    html_tag="nav",
)
