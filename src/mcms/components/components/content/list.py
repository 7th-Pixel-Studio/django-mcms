"""
List component.

This module defines the built-in MCMS List component.

The List component represents an HTML unordered or ordered list.
Its ``type`` field determines whether the component renders as a
``ul`` or ``ol`` element.

List items are represented by child ``ListItem`` RenderNodes rather
than by fields on the List component itself.
"""

from mcms.components.component import Component
from mcms.components.html import HTMLTagMap
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField

LIST = Component(
    metadata=ComponentMetadata(
        identifier="list",
        label="List",
        description="An ordered or unordered list.",
        category="content",
    ),
    html_tag=HTMLTagMap(
        field="type",
        values={
            "unordered": "ul",
            "ordered": "ol",
        },
    ),
    fields={
        "type": ChoiceField(
            name="type",
            choices=[
                Choice(
                    value="unordered",
                    label="Unordered List",
                ),
                Choice(
                    value="ordered",
                    label="Ordered List",
                ),
            ],
            default="unordered",
            required=True,
        ),
    },
)
