from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import BooleanField

DIALOG = Component(
    metadata=ComponentMetadata(
        identifier="dialog",
        label="Dialog",
        description="A native HTML dialog element.",
        category="overlay",
    ),
    html_tag="dialog"
)