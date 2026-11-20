from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

STACK = Component(
    metadata=ComponentMetadata(
        identifier="stack",
        label="Stack",
        description="A container for arranging content vertically.",
        category="layout",
    ),
    html_tag="div",
)
