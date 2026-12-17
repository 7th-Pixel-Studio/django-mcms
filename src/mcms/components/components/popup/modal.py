"""Modal component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

MODAL = Component(
    metadata=ComponentMetadata(
        identifier="modal",
        label="Modal",
        description="A container used as the content surface of a modal overlay.",
        category="overlay",
    ),
    html_tag="dialog",
    fields={
        "data-key": TextField(name="data-key", required=True, default="modal"),
    },
    attribute_fields={
        "data-key": "data-key",
    },
)
