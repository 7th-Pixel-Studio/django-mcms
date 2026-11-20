"""
Figure component.

This module defines the built-in MCMS Figure component.

The Figure component represents self-contained content such as an
image, illustration, diagram, or other referenced content.

The actual content is represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


FIGURE = Component(
    metadata=ComponentMetadata(
        identifier="figure",
        label="Figure",
        description="Self-contained content such as an image or illustration.",
        category="content",
    ),
    html_tag="figure",
)
