"""
Table component.

This module defines the built-in MCMS Table component.

The Table component represents tabular data. Its rows, headers,
cells, captions and other table structures are represented by child
RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


TABLE = Component(
    metadata=ComponentMetadata(
        identifier="table",
        label="Table",
        description="Tabular data arranged into rows and columns.",
        category="content",
    ),
    html_tag="table",
)
