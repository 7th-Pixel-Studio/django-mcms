"""Alert component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

ALERT = Component(
    metadata=ComponentMetadata(
        identifier="alert",
        label="Alert",
        description="A container for displaying an informational message.",
        category="feedback",
        variants=("info", "success", "warning", "danger"),
    ),
    html_tag="div",
    fields={
        "data-key": TextField(name="data-key", required=True, default="alert"),
    },
    attribute_fields={
        "data-key": "data-key",
    },
)
