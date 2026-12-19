"""
Heading component.

This module defines the built-in MCMS Heading component.

The Heading component represents a semantic HTML heading. Its heading
level determines which HTML heading element is rendered, from ``h1``
through ``h6``.

The component uses the ``value`` field as its textual content and the
``level`` field to determine the HTML element.
"""

from mcms.components.component import Component
from mcms.components.html import HTMLTagMap
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

HEADING = Component(
    metadata=ComponentMetadata(
        identifier="heading",
        label="Heading",
        description="A semantic HTML heading.",
        category="content",
    ),
    html_tag=HTMLTagMap(
        field="level",
        values={
            1: "h1",
            2: "h2",
            3: "h3",
            4: "h4",
            5: "h5",
            6: "h6",
        },
    ),
    fields={
        "level": ChoiceField(
            name="level",
            choices=[
                Choice(value=1, label="Heading 1"),
                Choice(value=2, label="Heading 2"),
                Choice(value=3, label="Heading 3"),
                Choice(value=4, label="Heading 4"),
                Choice(value=5, label="Heading 5"),
                Choice(value=6, label="Heading 6"),
            ],
            default=2,
        ),
        "content": TextField(name="content", required=True, default="Heading"),
    },
    content_field="content",
)
