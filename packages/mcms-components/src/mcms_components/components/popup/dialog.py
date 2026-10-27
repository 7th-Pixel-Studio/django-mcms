from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField

DIALOG = Component(
    metadata=ComponentMetadata(
        identifier="dialog",
        label="Dialog",
        description="A native HTML dialog element.",
        category="overlay",
    ),
    html_tag="dialog",
    fields={
        "data-key": TextField(
            name="data-key",
            required=True,
            default="dialog"
        ),
    },
    attribute_fields={
        "data-key": "data-key",
    }
)