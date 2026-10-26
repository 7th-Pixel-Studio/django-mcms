
from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

PRIMARY = Component(
    metadata=ComponentMetadata(
        identifier="primary",
        label="Primary",
        description="A container for main page content.",
        category="layout",
    ),
    html_tag="div",
)