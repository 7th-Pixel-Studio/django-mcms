"""
Tests for the MCMS page persistence repository.
"""

from __future__ import annotations

import pytest

from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageModel, PageVersionModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render import RenderNode, RenderTree


def create_page() -> Page:
    """
    Create a Page domain object suitable for repository tests.

    Returns:
        A new draft Page containing an empty RenderTree.
    """

    root = RenderNode(component_id="container")

    return Page(
        identifier="test-page",
        title="Test Page",
        slug="test-page",
        path="/test-page/",
        status=PageStatus.DRAFT,
        metadata={},
        render_tree=RenderTree(root=root),
    )


@pytest.mark.django_db
def test_create_page() -> None:
    """
    Verify that creating a Page persists both the page identity and
    its initial draft version.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    persisted_page = PageModel.objects.get(
        id=page.id,
    )

    assert persisted_page.identifier == page.identifier
    assert persisted_page.title == page.title
    assert persisted_page.slug == page.slug
    assert persisted_page.path == page.path

    version = PageVersionModel.objects.get(
        page=persisted_page,
    )

    assert version.version_number == 1
    assert version.status == PageStatus.DRAFT.value


@pytest.mark.django_db
def test_get_draft_page() -> None:
    """
    Verify that the repository reconstructs a draft Page from
    PageModel and its draft PageVersionModel.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    result = repository.get(
        identifier=page.identifier,
        status=PageStatus.DRAFT,
    )

    assert result.id == page.id
    assert result.identifier == page.identifier
    assert result.title == page.title
    assert result.slug == page.slug
    assert result.path == page.path
    assert result.status is PageStatus.DRAFT


@pytest.mark.django_db
def test_get_page_by_path() -> None:
    """
    Verify that a page can be retrieved using its URL path.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    result = repository.get_by_path(
        path="/test-page/",
        status=PageStatus.DRAFT,
    )

    assert result.id == page.id
    assert result.path == "/test-page/"
    assert result.status is PageStatus.DRAFT


@pytest.mark.django_db
def test_get_page_by_id() -> None:
    """
    Verify that a page can be retrieved using its persistent UUID.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    result = repository.get_by_id(
        page_id=page.id,
        status=PageStatus.DRAFT,
    )

    assert result.id == page.id
    assert result.identifier == page.identifier


@pytest.mark.django_db
def test_save_version_creates_next_draft_version() -> None:
    """
    Verify that saving a draft creates the next sequential version.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    page.title = "Updated Test Page"

    repository.save_version(page)

    persisted_page = PageModel.objects.get(
        id=page.id,
    )

    versions = PageVersionModel.objects.filter(
        page=persisted_page,
    ).order_by("version_number")

    assert versions.count() == 2

    first_version = versions[0]
    second_version = versions[1]

    assert first_version.version_number == 1
    assert first_version.status == PageStatus.ARCHIVED.value

    assert second_version.version_number == 2
    assert second_version.status == PageStatus.DRAFT.value


@pytest.mark.django_db
def test_save_version_archives_previous_draft() -> None:
    """
    Verify that saving a new draft archives the previous draft.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    repository.save_version(page)

    versions = PageVersionModel.objects.filter(
        page_id=page.id,
    ).order_by("version_number")

    assert versions.count() == 2

    assert versions[0].status == PageStatus.ARCHIVED.value
    assert versions[1].status == PageStatus.DRAFT.value


@pytest.mark.django_db
def test_publish_page() -> None:
    """
    Verify that publishing converts the current draft into the
    published version.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    published_page = repository.publish(
        page_id=page.id,
    )

    assert published_page.status is PageStatus.PUBLISHED

    versions = PageVersionModel.objects.filter(page_id=page.id).order_by(
        "version_number"
    )

    assert versions.count() == 2
    assert versions[0].status == PageStatus.PUBLISHED.value


@pytest.mark.django_db
def test_publish_archives_previous_published_version() -> None:
    """
    Verify that publishing a new draft archives the previous
    published version.
    """

    repository = PageRepository()
    page = create_page()

    repository.create(page)

    repository.publish(
        page_id=page.id,
    )

    versions = PageVersionModel.objects.filter(page_id=page.id).order_by(
        "version_number"
    )

    page.title = "Updated Page"

    page = repository.get(
        identifier=page.identifier,
        status=PageStatus.PUBLISHED,
    )

    page.status = PageStatus.DRAFT

    repository.save_version(page)

    published_page = repository.publish(
        page_id=page.id,
    )

    assert published_page.status is PageStatus.PUBLISHED

    versions = PageVersionModel.objects.filter(page_id=page.id).order_by(
        "version_number"
    )

    # 4 Versions since each publish creates a draft version of the current page version
    assert versions.count() == 4

    assert versions[0].status == PageStatus.ARCHIVED.value
    assert versions[1].status == PageStatus.ARCHIVED.value
    assert versions[2].status == PageStatus.PUBLISHED.value
    assert versions[3].status == PageStatus.DRAFT.value


@pytest.mark.django_db
def test_unpublished_changes_are_only_a_draft_that_differs() -> None:
    """
    A page has something to publish until it is published, and again once
    its draft is changed: the draft copy kept after publishing is not a change.
    """
    repository = PageRepository()
    page = create_page()
    repository.create(page)

    assert repository.has_unpublished_changes(page.id)

    repository.publish(page_id=page.id)
    assert not repository.has_unpublished_changes(page.id)

    draft = repository.get_by_id(page_id=page.id, status=PageStatus.DRAFT)
    draft.render_tree.add_child(
        draft.render_tree.root_id, RenderNode(component_id="container")
    )
    repository.update_version(draft)
    assert repository.has_unpublished_changes(page.id)
