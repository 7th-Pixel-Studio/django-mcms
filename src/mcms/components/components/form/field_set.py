"""
Fieldset component.

This module defines the built-in MCMS Fieldset component.

The Fieldset component represents an HTML ``<fieldset>`` element used
to group related form controls.

The contents of a Fieldset are represented by child RenderNodes.
A Legend component may be used as the first child to provide the
group's caption.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.string.text import TextField

FIELD_SET = Component(
    metadata=ComponentMetadata(
        identifier="field_set",
        label="Field Set",
        description="Groups related form controls.",
        category="form",
    ),
    html_tag="fieldset",
    fields={
        # ------------------------------------------------------------------
        # Form association
        # ------------------------------------------------------------------
        "form": TextField(
            name="form",
        ),
        # ------------------------------------------------------------------
        # Behaviour
        # ------------------------------------------------------------------
        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),
    },
    attribute_fields={
        "form": "form",
        "disabled": "disabled",
    },
)
