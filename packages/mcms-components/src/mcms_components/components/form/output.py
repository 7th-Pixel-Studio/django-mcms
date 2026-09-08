"""
Output component.

This module defines the built-in MCMS Output component.

The Output component represents an HTML ``<output>`` element used
to display the result of a calculation or user interaction.

The displayed result is represented by the ``value`` content field.
The ``for`` attribute may identify the controls that contributed to
the result.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


OUTPUT = Component(
    metadata=ComponentMetadata(
        identifier="output",
        label="Output",
        description="Displays the result of a calculation or interaction.",
        category="form",
    ),
    html_tag="output",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="output"
        ),

        "for": TextField(
            name="for",
        ),

        "name": TextField(
            name="name",
        ),
    },
    content_field="content",
    attribute_fields={
        "for": "for",
        "name": "name",
    },
)