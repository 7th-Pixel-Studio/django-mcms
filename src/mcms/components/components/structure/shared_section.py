"""
Shared section component (built in, M12b).

Places one of the site's shared sections: a part of a page edited once and
shown on every page (or layout) that places it. The renderer shows the
section's published content inside this element; ``section`` names it by
its identifier. A shared section cannot hold another one.
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

#: The component's identifier, which the renderer and the editor recognise.
SHARED_SECTION_COMPONENT = "shared_section"

#: The field naming the section (its identifier).
SECTION_FIELD = "section"

SHARED_SECTION = Component(
    metadata=ComponentMetadata(
        identifier=SHARED_SECTION_COMPONENT,
        label="Shared section",
        description=(
            "A part of a page edited once and shown wherever it is placed "
            "(MCMS Pages › Shared sections)."
        ),
        category="structure",
    ),
    html_tag="div",
    fields={
        SECTION_FIELD: TextField(name=SECTION_FIELD, required=True, default=""),
    },
)
