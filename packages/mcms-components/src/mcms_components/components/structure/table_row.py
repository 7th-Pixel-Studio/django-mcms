"""
Table row component.

This module defines the built-in MCMS TableRow component.

The TableRow component represents a row within a table section.
Its cells are represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


TABLE_ROW = Component(
    metadata=ComponentMetadata(
        identifier="table_row",
        label="Table Row",
        description="A row within a table.",
        category="content",
    ),
    html_tag="tr",
)
