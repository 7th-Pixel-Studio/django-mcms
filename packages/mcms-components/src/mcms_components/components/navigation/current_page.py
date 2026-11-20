from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

from mcms_content.fields import (
    TextField,
)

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
