"""
Main component.

This module defines the built-in MCMS Main component.

The Main component represents the dominant content of a document.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


MAIN = Component(
    metadata=ComponentMetadata(
        identifier="main",
        label="Main",
        description="The dominant content of a document.",
        category="structure",
    ),
    html_tag="main",
)
