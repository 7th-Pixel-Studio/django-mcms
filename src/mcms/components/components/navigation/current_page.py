"""Current Page component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

CURRENT_PAGE = Component(
    metadata=ComponentMetadata(
        identifier="current_page",
        label="Current Page",
        description="Displays the current page of a paginated collection.",
        category="navigation",
    ),
    html_tag="span",
    fields={
        "content": TextField(
            name="content",
            required=False,
            default="Page",
        ),
    },
    content_field="content",
)
