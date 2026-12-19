"""
Container component.

This module defines the built-in MCMS Container component.

The Container component represents a generic HTML ``div`` intended to
contain other components in the render tree. Its layout behaviour is
provided by the active MCMS theme rather than by the component
definition itself.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

CONTAINER = Component(
    metadata=ComponentMetadata(
        identifier="container",
        label="Container",
        description="A generic container for grouping components.",
        category="layout",
        variants=("narrow", "wide"),
    ),
    html_tag="div",
)
