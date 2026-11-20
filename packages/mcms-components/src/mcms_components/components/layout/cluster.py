from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

CLUSTER = Component(
    metadata=ComponentMetadata(
        identifier="cluster",
        label="Cluster",
        description="A container for grouping related content horizontally.",
        category="layout",
    ),
    html_tag="div",
)
