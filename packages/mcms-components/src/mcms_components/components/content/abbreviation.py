"""
Abbreviation component.

This module defines the built-in MCMS Abbreviation component.

The Abbreviation component represents an abbreviated form of a word
or phrase.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField


ABBREVIATION = Component(
    metadata=ComponentMetadata(
        identifier="abbreviation",
        label="Abbreviation",
        description="An abbreviated form of a word or phrase.",
        category="content",
    ),
    html_tag="abbr",
    fields={
        "title": TextField(
            name="content",
        ),
        "content": TextField(
            name="content",
            required=True,
            default="Abbreviation"

        ),
    },
    attribute_fields={
        "title": "title",
    },
    content_field="content",
)