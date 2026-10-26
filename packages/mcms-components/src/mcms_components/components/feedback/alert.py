from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

ALERT = Component(
    metadata=ComponentMetadata(
        identifier="alert",
        label="Alert",
        description="A container for displaying an informational message.",
        category="feedback",
    ),
    html_tag="div",
)
