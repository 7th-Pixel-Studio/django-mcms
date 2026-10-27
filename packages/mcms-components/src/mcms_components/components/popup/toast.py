from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

from mcms_content.fields import (
    TextField,
)

TOAST = Component(
    metadata=ComponentMetadata(
        identifier="toast",
        label="Toast",
        description="A container for displaying a brief notification.",
        category="feedback",
    ),
    html_tag="div",
    fields={
        "data-key": TextField(
            name="data-key",
            required=True,
            default="toast"
        ),
    },
    attribute_fields={
        "data-key": "data-key",
    }
)