"""
Select component.

This module defines the built-in MCMS Select component.

The Select component represents an HTML ``<select>`` control.
Selectable values are represented by child Option RenderNodes rather
than being embedded in the Select component definition.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.string.text import TextField

SELECT = Component(
    metadata=ComponentMetadata(
        identifier="select",
        label="Select",
        description="A control for selecting one or more options.",
        category="form",
    ),
    html_tag="select",
    fields={
        # ------------------------------------------------------------------
        # Form control attributes
        # ------------------------------------------------------------------
        "name": TextField(
            name="name",
        ),
        "autocomplete": TextField(
            name="autocomplete",
        ),
        # ------------------------------------------------------------------
        # Behaviour
        # ------------------------------------------------------------------
        "multiple": BooleanField(
            name="multiple",
            default=False,
        ),
        "required": BooleanField(
            name="required",
            default=False,
        ),
        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),
        "autofocus": BooleanField(
            name="autofocus",
            default=False,
        ),
        # ------------------------------------------------------------------
        # Display
        # ------------------------------------------------------------------
        "size": IntegerField(
            name="size",
        ),
        # ------------------------------------------------------------------
        # Form association
        # ------------------------------------------------------------------
        "form": TextField(
            name="form",
        ),
    },
    attribute_fields={
        "name": "name",
        "autocomplete": "autocomplete",
        "multiple": "multiple",
        "required": "required",
        "disabled": "disabled",
        "autofocus": "autofocus",
        "size": "size",
        "form": "form",
    },
)
