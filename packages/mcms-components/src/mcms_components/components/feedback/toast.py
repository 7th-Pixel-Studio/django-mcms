from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

TOAST = Component(
    metadata=ComponentMetadata(
        identifier="toast",
        label="Toast",
        description="A container for displaying a brief notification.",
        category="feedback",
    ),
    html_tag="div",
)