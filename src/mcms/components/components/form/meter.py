"""
Meter component.

This module defines the built-in MCMS Meter component.

The Meter component represents an HTML ``<meter>`` element used to
display a scalar measurement within a known range.

The measurement itself is represented by the ``value`` attribute.
Optional textual content may be provided through the ``label`` field.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.string.text import TextField

METER = Component(
    metadata=ComponentMetadata(
        identifier="meter",
        label="Meter",
        description="Displays a scalar measurement within a known range.",
        category="form",
    ),
    html_tag="meter",
    fields={
        # ------------------------------------------------------------------
        # Measurement
        # ------------------------------------------------------------------
        "value": IntegerField(name="value", required=True, default=0),
        "min": IntegerField(
            name="min",
        ),
        "max": IntegerField(
            name="max",
        ),
        "low": IntegerField(
            name="low",
        ),
        "high": IntegerField(
            name="high",
        ),
        "optimum": IntegerField(
            name="optimum",
        ),
        # ------------------------------------------------------------------
        # Fallback textual content
        # ------------------------------------------------------------------
        "label": TextField(
            name="label",
        ),
    },
    content_field="label",
    attribute_fields={
        "value": "value",
        "min": "min",
        "max": "max",
        "low": "low",
        "high": "high",
        "optimum": "optimum",
    },
)
