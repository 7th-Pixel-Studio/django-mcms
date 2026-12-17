"""Content component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

CONTENT = Component(
    metadata=ComponentMetadata(
        identifier="content",
        label="Content",
        description="A generic container for grouping page content.",
        category="layout",
    ),
    html_tag="div",
)
