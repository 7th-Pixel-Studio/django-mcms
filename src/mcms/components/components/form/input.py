"""
Input component.

This module defines the built-in MCMS Input component.

The Input component represents an HTML ``<input>`` element. A single
Input component supports the different HTML input types through its
configurable ``type`` field.

Input is a void HTML element and therefore does not have a content
field. Its values are represented through HTML attributes.

The component exposes the input-specific HTML attributes supported by
MCMS. Global HTML attributes, ARIA attributes and data attributes are
handled separately by the rendering system.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

INPUT = Component(
    metadata=ComponentMetadata(
        identifier="input",
        label="Input",
        description="A form input control.",
        category="form",
    ),
    html_tag="input",
    fields={
        # ------------------------------------------------------------------
        # Core input attributes
        # ------------------------------------------------------------------
        "type": ChoiceField(
            name="type",
            choices=[
                Choice(value="text", label="Text"),
                Choice(value="search", label="Search"),
                Choice(value="email", label="Email"),
                Choice(value="tel", label="Telephone"),
                Choice(value="url", label="URL"),
                Choice(value="password", label="Password"),
                Choice(value="number", label="Number"),
                Choice(value="range", label="Range"),
                Choice(value="date", label="Date"),
                Choice(value="month", label="Month"),
                Choice(value="week", label="Week"),
                Choice(value="time", label="Time"),
                Choice(
                    value="datetime-local",
                    label="Date and Time",
                ),
                Choice(value="color", label="Color"),
                Choice(value="checkbox", label="Checkbox"),
                Choice(value="radio", label="Radio"),
                Choice(value="file", label="File"),
                Choice(value="hidden", label="Hidden"),
                Choice(value="button", label="Button"),
                Choice(value="submit", label="Submit"),
                Choice(value="reset", label="Reset"),
                Choice(value="image", label="Image"),
            ],
            required=True,
            default="text",
        ),
        "name": TextField(
            name="name",
        ),
        "value": TextField(
            name="value",
        ),
        "placeholder": TextField(
            name="placeholder",
        ),
        # ------------------------------------------------------------------
        # Validation and constraint attributes
        # ------------------------------------------------------------------
        "required": BooleanField(
            name="required",
            default=False,
        ),
        "pattern": TextField(
            name="pattern",
        ),
        "min": TextField(
            name="min",
        ),
        "max": TextField(
            name="max",
        ),
        "step": TextField(
            name="step",
        ),
        "minlength": TextField(
            name="minlength",
        ),
        "maxlength": TextField(
            name="maxlength",
        ),
        # ------------------------------------------------------------------
        # Behaviour attributes
        # ------------------------------------------------------------------
        "disabled": BooleanField(
            name="disabled",
            default=False,
        ),
        "readonly": BooleanField(
            name="readonly",
            default=False,
        ),
        "multiple": BooleanField(
            name="multiple",
            default=False,
        ),
        "autofocus": BooleanField(
            name="autofocus",
            default=False,
        ),
        "autocomplete": TextField(
            name="autocomplete",
        ),
        "list": TextField(
            name="list",
        ),
        "checked": BooleanField(
            name="checked",
            default=False,
        ),
        # ------------------------------------------------------------------
        # Form association attributes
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
        "formmethod": TextField(
            name="formmethod",
        ),
        "formnovalidate": BooleanField(
            name="formnovalidate",
            default=False,
        ),
        "formtarget": TextField(
            name="formtarget",
        ),
        # ------------------------------------------------------------------
        # File input attributes
        # ------------------------------------------------------------------
        "accept": TextField(
            name="accept",
        ),
        "capture": TextField(
            name="capture",
        ),
        # ------------------------------------------------------------------
        # Image input attributes
        # ------------------------------------------------------------------
        "alt": TextField(
            name="alt",
        ),
        "src": TextField(
            name="src",
        ),
        "height": TextField(
            name="height",
        ),
        "width": TextField(
            name="width",
        ),
        # ------------------------------------------------------------------
        # Miscellaneous input attributes
        # ------------------------------------------------------------------
        "dirname": TextField(
            name="dirname",
        ),
        "size": TextField(
            name="size",
        ),
        "enterkeyhint": ChoiceField(
            name="enterkeyhint",
            choices=[
                Choice(value="enter", label="Enter"),
                Choice(value="done", label="Done"),
                Choice(value="go", label="Go"),
                Choice(value="next", label="Next"),
                Choice(value="previous", label="Previous"),
                Choice(value="search", label="Search"),
                Choice(value="send", label="Send"),
            ],
        ),
    },
    attribute_fields={
        # Core
        "type": "type",
        "name": "name",
        "value": "value",
        "placeholder": "placeholder",
        # Validation
        "required": "required",
        "pattern": "pattern",
        "min": "min",
        "max": "max",
        "step": "step",
        "minlength": "minlength",
        "maxlength": "maxlength",
        # Behaviour
        "disabled": "disabled",
        "readonly": "readonly",
        "multiple": "multiple",
        "autofocus": "autofocus",
        "autocomplete": "autocomplete",
        "list": "list",
        "checked": "checked",
        # Form association
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
        # File
        "accept": "accept",
        "capture": "capture",
        # Image
        "alt": "alt",
        "src": "src",
        "height": "height",
        "width": "width",
        # Miscellaneous
        "dirname": "dirname",
        "size": "size",
        "enterkeyhint": "enterkeyhint",
    },
)
