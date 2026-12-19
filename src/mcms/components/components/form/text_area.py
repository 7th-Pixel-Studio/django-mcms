"""
Textarea component.

This module defines the built-in MCMS Textarea component.

The Textarea component represents an HTML ``<textarea>`` element.
Unlike the Input component, textarea values are represented as the
content of the element rather than as a ``value`` HTML attribute.

The component exposes the textarea-specific HTML attributes supported
by MCMS. Global HTML attributes are inherited automatically through
the Component base class.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.long_text import LongTextField
from mcms.content.fields.string.text import TextField

TEXT_AREA = Component(
    metadata=ComponentMetadata(
        identifier="text_area",
        label="Text Area",
        description="A multiline text input control.",
        category="form",
    ),
    html_tag="textarea",
    fields={
        # ------------------------------------------------------------------
        # Content
        # ------------------------------------------------------------------
        "content": LongTextField(
            name="content",
        ),
        # ------------------------------------------------------------------
        # Form control attributes
        # ------------------------------------------------------------------
        "name": TextField(
            name="name",
        ),
        "placeholder": LongTextField(
            name="placeholder",
        ),
        "autocomplete": TextField(
            name="autocomplete",
        ),
        "dirname": TextField(
            name="dirname",
        ),
        # ------------------------------------------------------------------
        # Validation and constraints
        # ------------------------------------------------------------------
        "required": BooleanField(
            name="required",
            default=False,
        ),
        "minlength": IntegerField(
            name="minlength",
        ),
        "maxlength": IntegerField(
            name="maxlength",
        ),
        # ------------------------------------------------------------------
        # Behaviour
        # ------------------------------------------------------------------
        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),
        "readonly": BooleanField(
            name="readonly",
            default=False,
        ),
        "autofocus": BooleanField(
            name="autofocus",
            default=False,
        ),
        "wrap": ChoiceField(
            name="wrap",
            choices=[
                Choice(
                    value="hard",
                    label="Hard",
                ),
                Choice(
                    value="soft",
                    label="Soft",
                ),
                Choice(
                    value="off",
                    label="Off",
                ),
            ],
        ),
        # ------------------------------------------------------------------
        # Display dimensions
        # ------------------------------------------------------------------
        "rows": IntegerField(
            name="rows",
        ),
        "cols": IntegerField(
            name="cols",
        ),
        # ------------------------------------------------------------------
        # Form association
        # ------------------------------------------------------------------
        "form": TextField(
            name="form",
        ),
    },
    content_field="content",
    attribute_fields={
        # Form control
        "name": "name",
        "placeholder": "placeholder",
        "autocomplete": "autocomplete",
        "dirname": "dirname",
        # Validation
        "required": "required",
        "minlength": "minlength",
        "maxlength": "maxlength",
        # Behaviour
        "disabled": "disabled",
        "readonly": "readonly",
        "autofocus": "autofocus",
        "wrap": "wrap",
        # Dimensions
        "rows": "rows",
        "cols": "cols",
        # Form association
        "form": "form",
    },
)
