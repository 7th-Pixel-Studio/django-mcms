"""Primary component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField

PRIMARY = Component(
    metadata=ComponentMetadata(
        identifier="primary",
        label="Primary",
        description="A container for main page content.",
        category="layout",
    ),
    fields={
        "layout-content": BooleanField(
            name="layout-content", required=False, default=False
        ),
    },
    html_tag="div",
)
