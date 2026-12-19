"""
Tests for the MCMS Page lifecycle.
"""

from uuid import UUID

import pytest

from mcms.design import Style
from mcms.pages import Page, PageStatus
from mcms.pages.exceptions import InvalidPageStateTransition
from mcms.render import RenderNode, RenderTree

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")


def create_root_node() -> RenderNode:
    return RenderNode(
        id=ROOT_ID,
        component_id="container",
        values={
            "id": str(ROOT_ID),
        },
        style=Style(
            properties={
                "display": "flex",
            }
        ),
    )


def create_test_tree() -> RenderTree:
    root = create_root_node()

    return RenderTree(
        root=root,
    )


def create_page(render_tree=create_test_tree()) -> Page:
    """
    Create a draft page for lifecycle tests.
    """

    return Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )


def test_new_page_is_draft(render_tree=create_test_tree()) -> None:
    """
    Verify that a newly created page starts as a draft.
    """

    page = create_page(render_tree=create_test_tree())

    assert page.status is PageStatus.DRAFT


def test_draft_page_can_be_published(render_tree=create_test_tree()) -> None:
    """
    Verify that a draft page can be published.
    """

    page = create_page(render_tree=create_test_tree())

    page.publish()

    assert page.status is PageStatus.PUBLISHED


def test_published_page_can_be_unpublished(render_tree=create_test_tree()) -> None:
    """
    Verify that a published page can be returned to draft status.
    """

    page = create_page(render_tree=create_test_tree())
    page.publish()

    page.unpublish()

    assert page.status is PageStatus.DRAFT


def test_published_page_can_be_archived(render_tree=create_test_tree()) -> None:
    """
    Verify that a published page can be archived.
    """

    page = create_page(render_tree=create_test_tree())
    page.publish()

    page.archive()

    assert page.status is PageStatus.ARCHIVED


def test_archived_page_can_be_restored(render_tree=create_test_tree()) -> None:
    """
    Verify that an archived page can be restored to draft status.
    """

    page = create_page(render_tree=create_test_tree())
    page.publish()
    page.archive()

    page.restore()

    assert page.status is PageStatus.DRAFT


def test_published_page_cannot_be_published_again(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that a published page cannot be published again.
    """

    page = create_page(render_tree)
    page.publish()

    with pytest.raises(InvalidPageStateTransition):
        page.publish()


def test_draft_page_cannot_be_unpublished(render_tree=create_test_tree()) -> None:
    """
    Verify that a draft page cannot be unpublished.
    """

    page = create_page(render_tree)

    with pytest.raises(InvalidPageStateTransition):
        page.unpublish()


def test_draft_page_cannot_be_archived(render_tree=create_test_tree()) -> None:
    """
    Verify that a draft page cannot be archived.
    """

    page = create_page(render_tree)

    with pytest.raises(InvalidPageStateTransition):
        page.archive()


def test_published_page_cannot_be_restored(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that a published page cannot be restored.
    """

    page = create_page(render_tree)
    page.publish()

    with pytest.raises(InvalidPageStateTransition):
        page.restore()


def test_archived_page_cannot_be_published(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that an archived page cannot be published directly.
    """

    page = create_page(render_tree)
    page.publish()
    page.archive()

    with pytest.raises(InvalidPageStateTransition):
        page.publish()
