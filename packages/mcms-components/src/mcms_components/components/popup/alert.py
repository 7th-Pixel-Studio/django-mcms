from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

from mcms_content.fields import (
    TextField,
)

ALERT = Component(
    metadata=ComponentMetadata(
        identifier="alert",
        label="Alert",
        description="A container for displaying an informational message.",
        category="feedback",
    ),
    html_tag="div",
    fields={
        "data-key": TextField(
            name="data-key",
            required=True,
            default="alert"
        ),
    },
    attribute_fields={
        "data-key": "data-key",
    }
)
