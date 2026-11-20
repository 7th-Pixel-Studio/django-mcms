"""
Table body component.

This module defines the built-in MCMS TableBody component.

The TableBody component represents the primary body of a table.
Its rows are represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


TABLE_BODY = Component(
    metadata=ComponentMetadata(
        identifier="table_body",
        label="Table Body",
        description="The primary body section of a table.",
        category="content",
    ),
    html_tag="tbody",
)
