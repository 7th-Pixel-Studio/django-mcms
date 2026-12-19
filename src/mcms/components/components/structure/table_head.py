"""
Table head component.

This module defines the built-in MCMS TableHead component.

The TableHead component represents the header section of a table.
Its rows are represented by child RenderNodes.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

TABLE_HEAD = Component(
    metadata=ComponentMetadata(
        identifier="table_head",
        label="Table Head",
        description="The header section of a table.",
        category="content",
    ),
    html_tag="thead",
)
