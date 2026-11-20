"""
Table foot component.

This module defines the built-in MCMS TableFoot component.

The TableFoot component represents the footer section of a table.
Its rows are represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


TABLE_FOOT = Component(
    metadata=ComponentMetadata(
        identifier="table_foot",
        label="Table Foot",
        description="The footer section of a table.",
        category="content",
    ),
    html_tag="tfoot",
)
