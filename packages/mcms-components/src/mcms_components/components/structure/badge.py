
from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import TextField

BADGE = Component(
    metadata=ComponentMetadata(
        identifier="badge",
        label="Badge",
        description="A compact label for displaying a short status or category.",
        category="display",
    ),
    html_tag="div",
    fields={
        "content": TextField(
            name="content",
            required=False,
            default="Badge",
        ),
    },
    content_field="content",
)