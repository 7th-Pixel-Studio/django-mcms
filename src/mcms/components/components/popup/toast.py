"""Toast component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

TOAST = Component(
    metadata=ComponentMetadata(
        identifier="toast",
        label="Toast",
        description="A container for displaying a brief notification.",
        category="feedback",
        variants=("info", "success", "warning", "danger"),
    ),
    html_tag="div",
    fields={
        "data-key": TextField(name="data-key", required=True, default="toast"),
    },
    attribute_fields={
        "data-key": "data-key",
    },
)
