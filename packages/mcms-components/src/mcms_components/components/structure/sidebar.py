"""
Sidebar component.

This module defines the built-in MCMS Sidebar component.

The Sidebar component represents content that is related to the
surrounding content but is not part of its primary flow.

The component is represented by the semantic HTML ``aside`` element.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


SIDEBAR = Component(
    metadata=ComponentMetadata(
        identifier="sidebar",
        label="Sidebar",
        description="Content related to the surrounding content.",
        category="structure",
    ),
    html_tag="aside",
)
