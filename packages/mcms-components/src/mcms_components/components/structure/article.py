"""
Article component.

This module defines the built-in MCMS Article component.

The Article component represents a self-contained piece of content
that can be independently distributed or reused.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


ARTICLE = Component(
    metadata=ComponentMetadata(
        identifier="article",
        label="Article",
        description="A self-contained piece of content.",
        category="structure",
    ),
    html_tag="article",
)
