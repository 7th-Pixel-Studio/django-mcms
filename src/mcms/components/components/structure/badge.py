"""Badge component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

BADGE = Component(
    metadata=ComponentMetadata(
        identifier="badge",
        label="Badge",
        description="A compact label for displaying a short status or category.",
        category="display",
        variants=("accent", "success", "warning", "danger"),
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
