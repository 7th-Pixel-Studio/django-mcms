"""Stack component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

STACK = Component(
    metadata=ComponentMetadata(
        identifier="stack",
        label="Stack",
        description="A container for arranging content vertically.",
        category="layout",
    ),
    html_tag="div",
)
