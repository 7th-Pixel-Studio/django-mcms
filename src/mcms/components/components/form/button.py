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

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

BUTTON = Component(
    metadata=ComponentMetadata(
        identifier="button",
        label="Button",
        description="A clickable button control.",
        category="form",
        variants=("secondary", "ghost", "danger"),
    ),
    html_tag="button",
    fields={
        # ------------------------------------------------------------------
        # Content
        # ------------------------------------------------------------------
        "content": TextField(name="content", required=True, default="Button"),
        # ------------------------------------------------------------------
        # Popup interaction
        # ------------------------------------------------------------------
        "data-mcms-popup-key": TextField(name="data-mcms-popup-key", required=False),
        "data-mcms-popup-type": TextField(name="data-mcms-popup-type", required=False),
        "data-mcms-popup-close-key": TextField(
            name="data-mcms-popup-close-key", required=False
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
        # Interactive behabior
        "data-mcms-popup-key": "data-mcms-popup-key",
        "data-mcms-popup-type": "data-mcms-popup-type",
        "data-mcms-popup-close-key": "data-mcms-popup-close-key",
        # Form association
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
    },
)
