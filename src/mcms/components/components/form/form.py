"""
Form component.

This module defines the built-in MCMS Form component.

The Form component represents an HTML form and acts as a container
for form controls and other child RenderNodes.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

FORM = Component(
    metadata=ComponentMetadata(
        identifier="form",
        label="Form",
        description="A container for user-input controls.",
        category="form",
    ),
    html_tag="form",
    fields={
        "accept_charset": TextField(
            name="accept_charset",
            required=False,
        ),
        "action": TextField(
            name="action",
            required=False,
        ),
        "autocomplete": ChoiceField(
            name="autocomplete",
            choices=[
                Choice("on", "ON"),
                Choice("off", "OFF"),
            ],
            required=False,
        ),
        "enctype": ChoiceField(
            name="enctype",
            choices=[
                Choice("application/x-www-form-urlencoded", "POST Params"),
                Choice("multipart/form-data", "Files/Binary Data"),
                Choice("text/plain", "Plain Text"),
            ],
            required=False,
        ),
        "method": ChoiceField(
            name="method",
            choices=[
                Choice("get", "GET"),
                Choice("post", "POST"),
                Choice("dialog", "DIALOG"),
            ],
            required=False,
        ),
        "name": TextField(
            name="name",
            required=False,
        ),
        "novalidate": BooleanField(
            name="novalidate",
            required=False,
        ),
        "rel": TextField(
            name="rel",
            required=False,
        ),
        "target": ChoiceField(
            name="target",
            choices=[
                Choice("_self", "Current Tab"),
                Choice("_blank", "New Tab"),
                Choice("_parent", "Parent Frame"),
                Choice("_top", "Browser Window"),
            ],
            required=False,
        ),
    },
    attribute_fields={
        "accept-charset": "accept_charset",
        "action": "action",
        "autocomplete": "autocomplete",
        "enctype": "enctype",
        "method": "method",
        "name": "name",
        "novalidate": "novalidate",
        "rel": "rel",
        "target": "target",
    },
)
