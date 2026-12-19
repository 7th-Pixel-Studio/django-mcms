"""
Option component.

This module defines the built-in MCMS Option component.

The Option component represents an HTML ``<option>`` element used
primarily as a child of a Select component.

The option's displayed text is represented by the ``label`` content
field, while its HTML value and state are represented through
attributes.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.string.text import TextField

OPTION = Component(
    metadata=ComponentMetadata(
        identifier="option",
        label="Option",
        description="An option within a select control.",
        category="form",
    ),
    html_tag="option",
    fields={
        # ------------------------------------------------------------------
        # Content
        # ------------------------------------------------------------------
        "content": TextField(name="content", required=True, default="option"),
        # ------------------------------------------------------------------
        # Option attributes
        # ------------------------------------------------------------------
        "value": TextField(
            name="value",
        ),
        "selected": BooleanField(
            name="selected",
            default=False,
        ),
        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),
    },
    content_field="content",
    attribute_fields={
        "value": "value",
        "selected": "selected",
        "disabled": "disabled",
    },
)
