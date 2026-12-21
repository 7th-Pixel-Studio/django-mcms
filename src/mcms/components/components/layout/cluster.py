"""Cluster component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata

CLUSTER = Component(
    metadata=ComponentMetadata(
        identifier="cluster",
        label="Cluster",
        description="A container for grouping related content horizontally.",
        category="layout",
        variants=("center", "spread"),
    ),
    html_tag="div",
)
