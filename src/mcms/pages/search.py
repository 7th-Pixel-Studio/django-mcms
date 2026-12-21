"""
Site search over published pages.

When a page is published, the text of its components (headings, paragraphs,
labels: every text field of every component, but not data-bound values) is
stored with the published version. Searching matches the title, description
and that text, on the request's site, leaving out pages marked "noindex",
pages whose path has parameters, and pages not everyone may see. The text of
elements not everyone may see (an Access rule) is never stored, so search
results cannot show it.

On PostgreSQL, search uses full-text search ranked by relevance. On other
databases every word must appear (case-insensitive), ordered by title.

A results page uses a data context of type ``Search`` whose source is the
search text, usually ``--query.q--`` from a GET form with a ``q`` field. Each
result has ``title``, ``path``, ``description`` and ``excerpt``.
"""

from __future__ import annotations

from typing import Any

from django.db import connection
from django.db.models import Q, QuerySet

from mcms.components.components.structure.shared_section import (
    SECTION_FIELD,
    SHARED_SECTION_COMPONENT,
)
from mcms.content.fields.string.base import BaseStringField
from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.base import DataExpression
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.query import Query
from mcms.data.resolvers.base import DataSourceResolver
from mcms.pages.enums import PageStatus
from mcms.render.protocols import ComponentLookup, SectionLookup
from mcms.render.tree import RenderTree

#: Longest search text accepted; longer input is cut.
MAX_QUERY_LENGTH = 200
#: Most results returned (pagination and limits apply within these).
MAX_RESULTS = 100
#: Characters of text shown around the first match.
EXCERPT_LENGTH = 160


def extract_text(
    tree: RenderTree,
    components: ComponentLookup,
    sections: SectionLookup | None = None,
    *,
    _in_section: bool = False,
) -> str:
    """
    Return the searchable text of a tree: its components' text values.

    Values that are data expressions, nodes whose component is not
    installed, and elements not everyone may see (with what they hold) are
    skipped. With ``sections``, the text of the shared sections the tree
    places is included (a section inside a section is not, as on the page).
    """
    hidden: set[Any] = set()
    for node_id in tree.subtree_ids(tree.root_id):
        audience = tree.get_node(node_id).values.get("access")
        if audience and audience != "everyone" and node_id not in hidden:
            hidden.update(tree.subtree_ids(node_id))
    parts: list[str] = []
    for node_id in tree.subtree_ids(tree.root_id):
        if node_id in hidden:
            continue
        node = tree.get_node(node_id)
        if node.component_id == SHARED_SECTION_COMPONENT:
            identifier = str(node.values.get(SECTION_FIELD) or "").strip()
            section = (
                sections.section_tree(identifier)
                if sections is not None and identifier and not _in_section
                else None
            )
            if section is not None:
                text = extract_text(section, components, sections, _in_section=True)
                if text:
                    parts.append(text)
            continue
        try:
            component = components.get(node.component_id)
        except Exception:
            continue
        for name, field in component.fields.items():
            value = node.values.get(name)
            if (
                name == "id"
                or not isinstance(field, BaseStringField)
                or not isinstance(value, str)
                or not value.strip()
                or DataExpression.contains_expression(value)
            ):
                continue
            parts.append(value.strip())
    return "\n".join(parts)


def _published(site_id: int) -> QuerySet[Any]:
    """Published, indexable versions of the site's pages without parameters."""
    from mcms.pages.models.pages import PageVersionModel

    return (
        PageVersionModel.objects.filter(
            status=PageStatus.PUBLISHED.value,
            page__site_id=site_id,
            page__noindex=False,
            # Only pages everyone may see (an empty access rule).
            page__access={},
        )
        .exclude(page__path__contains="<")
        .select_related("page")
    )


def search_pages(text: str, site_id: int) -> list[dict[str, str]]:
    """Return the pages of ``site_id`` matching ``text``, best matches first."""
    text = " ".join(text.split())[:MAX_QUERY_LENGTH]
    if not text:
        return []
    versions = _published(site_id)
    if connection.vendor == "postgresql":
        versions = _postgres_search(versions, text)
    else:
        for word in text.split():
            versions = versions.filter(
                Q(page__title__icontains=word)
                | Q(page__description__icontains=word)
                | Q(search_text__icontains=word)
            )
        versions = versions.order_by("page__title")
    return [
        {
            "title": version.page.title,
            "path": version.page.path,
            "description": version.page.description,
            "excerpt": excerpt(version.search_text or version.page.description, text),
        }
        for version in versions[:MAX_RESULTS]
    ]


def _postgres_search(versions: QuerySet[Any], text: str) -> QuerySet[Any]:
    """Rank versions with PostgreSQL full-text search."""
    from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector

    vector = (
        SearchVector("page__title", weight="A")
        + SearchVector("page__description", weight="B")
        + SearchVector("search_text", weight="C")
    )
    query = SearchQuery(text, search_type="websearch")
    # Filter on the match (``vector @@ query``: every word must match), not on
    # the rank: ts_rank is above zero for pages that match only some of the
    # words, so "tall lions" found a page about tall giraffes (C50).
    # The stubs type SearchVector arithmetic as Any; the result is a QuerySet.
    ranked: QuerySet[Any] = (
        versions.annotate(document=vector, rank=SearchRank(vector, query))
        .filter(document=query)
        .order_by("-rank", "page__title")
    )
    return ranked


def excerpt(text: str, search: str, length: int = EXCERPT_LENGTH) -> str:
    """Return about ``length`` characters of ``text`` around the first match."""
    flat = " ".join(text.split())
    if len(flat) <= length:
        return flat
    lowered = flat.lower()
    positions = [lowered.find(word.lower()) for word in search.split()]
    found = [position for position in positions if position >= 0]
    start = max(min(found) - length // 3, 0) if found else 0
    end = min(start + length, len(flat))
    return (
        ("…" if start else "")
        + flat[start:end].strip()
        + ("…" if end < len(flat) else "")
    )


class SearchDataSourceResolver(DataSourceResolver):
    """Data context type ``Search``: the request site's pages matching the source."""

    def __init__(self) -> None:
        self._values = DataValueResolver()

    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """Return matching pages (a list), filtered by the context's query."""
        from mcms.sites.services import current_site, default_site_id

        text = self._values.resolve(context.source, runtime_context)
        request = runtime_context.request
        site_id = current_site(request).id if request is not None else default_site_id()
        results = search_pages(str(text or ""), site_id)
        return Query.parse(context.query).run_on_items(results, runtime_context)
