"""
List item component.

This module defines the built-in MCMS ListItem component.

The ListItem component represents an HTML ``li`` element. Its ``value``
field provides the textual content of the item.

The component can also contain child RenderNodes, allowing nested
content and nested lists to be represented by the render tree.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

LIST_ITEM = Component(
    metadata=ComponentMetadata(
        identifier="list_item",
        label="List Item",
        description="An item within an ordered or unordered list.",
        category="content",
    ),
    html_tag="li",
    fields={
        "content": TextField(
            name="content",
            required=False,
        ),
    },
    content_field="content",
)
