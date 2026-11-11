
from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

from mcms_content.fields import BooleanField

PRIMARY = Component(
    metadata=ComponentMetadata(
        identifier="primary",
        label="Primary",
        description="A container for main page content.",
        category="layout",
    ),
    fields={
        "layout-content": BooleanField(
            name="layout-content",
            required=False,
            default=False
        ),
    },
    html_tag="div",
)