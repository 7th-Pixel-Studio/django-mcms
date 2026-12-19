"""Dialog component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

DIALOG = Component(
    metadata=ComponentMetadata(
        identifier="dialog",
        label="Dialog",
        description="A native HTML dialog element.",
        category="overlay",
    ),
    html_tag="dialog",
    fields={
        "data-key": TextField(name="data-key", required=True, default="dialog"),
    },
    attribute_fields={
        "data-key": "data-key",
    },
)
