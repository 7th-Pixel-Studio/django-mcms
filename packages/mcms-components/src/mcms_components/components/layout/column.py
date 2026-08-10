"""
Row component.

This module defines the built-in MCMS Container component.

The Row component represents a generic HTML ``div`` intended to
contain other components in the render tree. Its layout behaviour is
provided by the active MCMS theme rather than by the component
definition itself.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


COLUMN = Component(
    metadata=ComponentMetadata(
        identifier="column",
        label="Column",
        description="A container with a column layout.",
        category="layout",
    ),
    html_tag="div",
)