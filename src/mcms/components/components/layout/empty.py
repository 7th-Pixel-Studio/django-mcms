"""
Empty component.

This module defines the built-in MCMS Empty component.

The Empty component represents a component that is not
rendered. This can be used to cluster children without
needing an actual component to be rendered. This can be
used in situations such as a root of a page that has
multiple children but doesn't need a closing container
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField

EMPTY = Component(
    metadata=ComponentMetadata(
        identifier="empty",
        label="Row",
        description="An Empty Component that has no rendering needs.",
        category="layout",
    ),
    fields={
        "layout-content": BooleanField(
            name="layout-content", required=False, default=False
        ),
    },
    html_tag=None,
)
