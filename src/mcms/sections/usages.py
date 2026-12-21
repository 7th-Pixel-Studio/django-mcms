"""
Where shared sections are placed: in pages and layouts of their site.

A section is *used* by a page when the page's draft or published version
holds a ``shared_section`` element naming it, and by a layout when the
layout's tree does. Sections in use cannot be deleted.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from mcms.components.components.structure.shared_section import (
    SECTION_FIELD,
    SHARED_SECTION_COMPONENT,
)
from mcms.layouts.models.layout import LayoutModel
from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageVersionModel
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree

_serializer = RenderTreeSerializer()


@dataclass(frozen=True, slots=True)
class Usage:
    """A page or layout that places a section."""

    #: ``"page"`` or ``"layout"``.
    kind: str
    #: The page's or layout's id.
    id: str
    #: What people recognise it by: ``Page "Home" (/)``, ``Layout "Main"``.
    label: str


def _text(stored: Any) -> str:
    """Return a stored tree as JSON text."""
    return stored if isinstance(stored, str) else json.dumps(stored)


def section_identifiers(tree: RenderTree) -> set[str]:
    """Return the identifiers of the sections ``tree`` places."""
    found: set[str] = set()
    for node_id in tree.subtree_ids(tree.root_id):
        node = tree.get_node(node_id)
        if node.component_id == SHARED_SECTION_COMPONENT:
            identifier = str(node.values.get(SECTION_FIELD) or "").strip()
            if identifier:
                found.add(identifier)
    return found


def _places(stored: Any, identifier: str) -> bool:
    """Whether a stored tree places the section ``identifier``."""
    text = _text(stored)
    if SHARED_SECTION_COMPONENT not in text or identifier not in text:
        return False  # most trees: no need to read them
    try:
        tree = _serializer.from_json(text)
    except Exception:
        return False
    return identifier in section_identifiers(tree)


def _page_versions(site_id: int) -> Iterator[PageVersionModel]:
    """The draft and published versions of the site's pages."""
    return (
        PageVersionModel.objects.filter(page__site_id=site_id)
        .exclude(status=PageStatus.ARCHIVED.value)
        .select_related("page")
        .iterator()
    )


def section_usages(site_id: int, identifier: str) -> list[Usage]:
    """Return the pages and layouts of the site that place the section."""
    usages: dict[str, Usage] = {}
    for version in _page_versions(site_id):
        page = version.page
        key = f"page:{page.pk}"
        if key not in usages and _places(version.render_tree, identifier):
            usages[key] = Usage(
                "page", str(page.pk), f'Page "{page.title}" ({page.path})'
            )
    for layout in LayoutModel.objects.filter(site_id=site_id):
        if _places(layout.render_tree, identifier):
            usages[f"layout:{layout.pk}"] = Usage(
                "layout", str(layout.pk), f'Layout "{layout.name}"'
            )
    return sorted(usages.values(), key=lambda usage: (usage.kind, usage.label))


def reindex_pages_using(site_id: int, identifier: str) -> int:
    """
    Rebuild the search text of the site's published pages that place the section.

    Returns how many were rebuilt.
    """
    from mcms.pages.repository import _search_text
    from mcms.sections.lookup import SiteSections

    sections = SiteSections(site_id)
    count = 0
    for version in PageVersionModel.objects.filter(
        page__site_id=site_id, status=PageStatus.PUBLISHED.value
    ):
        if _places(version.render_tree, identifier):
            version.search_text = _search_text(version.render_tree, sections=sections)
            version.save(update_fields=["search_text"])
            count += 1
    return count
