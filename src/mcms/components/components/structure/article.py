"""
Article component.

This module defines the built-in MCMS Article component.

The Article component represents a self-contained piece of content
that can be independently distributed or reused.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

ARTICLE = Component(
    metadata=ComponentMetadata(
        identifier="article",
        label="Article",
        description="A self-contained piece of content.",
        category="structure",
        variants=("card",),
    ),
    html_tag="article",
)
