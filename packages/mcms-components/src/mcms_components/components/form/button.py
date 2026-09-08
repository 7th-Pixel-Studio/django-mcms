"""
Button component.

This module defines the built-in MCMS Button component.

The Button component represents an HTML ``<button>`` element.
Its visible text is represented by the ``value`` content field, while
its behaviour and form-related properties are represented through
HTML attributes.

A Button may contain more complex child components in the future,
but the built-in primitive uses a textual value as its content.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import (
    BooleanField,
    ChoiceField,
    TextField,
)
from mcms_content import Choice

BUTTON = Component(
    metadata=ComponentMetadata(
        identifier="button",
        label="Button",
        description="A clickable button control.",
        category="form",
    ),
    html_tag="button",
    fields={
        # ------------------------------------------------------------------
        # Content
        # ------------------------------------------------------------------

        "content": TextField(
            name="content",
            required=True,
            default="Button"
        ),

        # ------------------------------------------------------------------
        # Button behaviour
        # ------------------------------------------------------------------

        "type": ChoiceField(
            name="type",
            choices=[
                Choice(
                    value="button",
                    label="Button",
                ),
                Choice(
                    value="submit",
                    label="Submit",
                ),
                Choice(
                    value="reset",
                    label="Reset",
                ),
            ],
            required=True,
            default="button",
        ),

        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),

        # ------------------------------------------------------------------
        # Form association
        # ------------------------------------------------------------------

        "form": TextField(
            name="form",
        ),

        "formaction": TextField(
            name="formaction",
        ),

        "formenctype": TextField(
            name="formenctype",
        ),

        "formmethod": ChoiceField(
            name="formmethod",
            choices=[
                Choice(
                    value="get",
                    label="GET",
                ),
                Choice(
                    value="post",
                    label="POST",
                ),
                Choice(
                    value="dialog",
                    label="Dialog",
                ),
            ],
        ),

        "formnovalidate": BooleanField(
            name="formnovalidate",
            default=False,
        ),

        "formtarget": TextField(
            name="formtarget",
        ),
    },
    content_field="content",
    attribute_fields={
        # Button behaviour
        "type": "type",
        "disabled": "disabled",

        # Form association
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
    },
)