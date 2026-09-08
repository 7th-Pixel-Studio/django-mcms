"""
Label component.

This module defines the built-in MCMS Label component.

The Label component represents a caption for a form control. Its
textual content is provided by the ``value`` field, while the
``for`` HTML attribute identifies the form control associated with
the label.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


LABEL = Component(
    metadata=ComponentMetadata(
        identifier="label",
        label="Label",
        description="A label for a form control.",
        category="form",
    ),
    html_tag="label",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Label"
        ),
        "for": TextField(
            name="for",
            required=False,
            default=""
        ),
    },
    content_field="content",
    attribute_fields={
        "for": "for",
    },
)