"""
Time component.

This module defines the built-in MCMS Time component.

The Time component represents a date, time, or duration in a document.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


TIME = Component(
    metadata=ComponentMetadata(
        identifier="time",
        label="Time",
        description="A date, time, or duration.",
        category="content",
    ),
    html_tag="time",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Time"
        ),
        "datetime": TextField(
            name="datetime",
            required=False,
        ),
    },
    content_field="content",
    attribute_fields={
        "datetime": "datetime"
    }
)