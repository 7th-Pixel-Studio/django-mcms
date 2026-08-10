"""
Form component.

This module defines the built-in MCMS Form component.

The Form component represents an HTML form and acts as a container
for form controls and other child RenderNodes.

Form attributes such as action and method are represented through
the component's attribute field definitions and are rendered by the
MCMS renderer.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


FORM = Component(
    metadata=ComponentMetadata(
        identifier="form",
        label="Form",
        description="A container for user-input controls.",
        category="form",
    ),
    html_tag="form",
)