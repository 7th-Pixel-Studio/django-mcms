"""
Page lookup fixes from M1.

* Asking for the published version returns the published version, not a newer
  draft. (The status filter used to be discarded, so unpublished edits were
  visible on the public site.)
* An unknown path raises ``PageRepositoryError`` instead of ``DoesNotExist``.
* ``Page.clone()`` keeps the layout (review item C11).
"""

from __future__ import annotations

import pytest

from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import PageRepositoryError
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


def _page(title: str = "Original", layout: str | None = None) -> Page:
    return Page(
        identifier="lookup-page",
        title=title,
        slug="lookup-page",
        path="/lookup-page/",
        status=PageStatus.DRAFT,
        metadata={},
        render_tree=RenderTree(root=RenderNode(component_id="container")),
        layout=layout,
    )


@pytest.mark.django_db
def test_published_lookup_ignores_newer_drafts() -> None:
    repository = PageRepository()
    page, _model = repository.create(_page())
    repository.publish(page_id=page.id)

    # Edit the page after publishing: add a node to the newer draft version.
    draft = repository.get_by_id(page_id=page.id, status=None)
    draft.render_tree.add_child(
        parent_id=draft.render_tree.root_id,
        child=RenderNode(component_id="container"),
    )
    repository.update_version(draft)

    published = repository.get_by_path(
        path="/lookup-page/", status=PageStatus.PUBLISHED
    )
    latest = repository.get_by_id(page_id=page.id, status=None)

    assert published.status is PageStatus.PUBLISHED
    assert published.render_tree.get_children(published.render_tree.root_id) == []
    assert len(latest.render_tree.get_children(latest.render_tree.root_id)) == 1


@pytest.mark.django_db
def test_published_lookup_of_a_never_published_page_fails() -> None:
    repository = PageRepository()
    repository.create(_page())

    with pytest.raises(PageRepositoryError, match="no published version"):
        repository.get_by_path(path="/lookup-page/", status=PageStatus.PUBLISHED)


@pytest.mark.django_db
def test_unknown_path_raises_page_repository_error() -> None:
    with pytest.raises(PageRepositoryError, match="No page exists"):
        PageRepository().get_by_path(path="/nowhere/", status=PageStatus.PUBLISHED)


def test_clone_keeps_the_layout() -> None:
    clone = _page(layout="blog").clone()

    assert clone.layout == "blog"
    assert clone.status is PageStatus.DRAFT
