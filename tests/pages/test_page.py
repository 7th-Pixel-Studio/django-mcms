"""
Tests for the MCMS Page domain object.
"""

from uuid import UUID

from mcms.design import Style
from mcms.pages import Page, PageStatus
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


def test_page_defaults_to_draft(render_tree=create_test_tree()) -> None:
    """
    Verify that newly created pages are drafts by default.
    """

    page = Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )

    assert page.status is PageStatus.DRAFT


def test_page_generates_id(render_tree=create_test_tree()) -> None:
    """
    Verify that a page receives a unique UUID when created.
    """

    page = Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )

    assert isinstance(page.id, UUID)


def test_page_initializes_empty_metadata(render_tree=create_test_tree()) -> None:
    """
    Verify that metadata defaults to an empty dictionary.
    """

    page = Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )

    assert page.metadata == {}


def test_page_clone_creates_independent_page(render_tree=create_test_tree()) -> None:
    """
    Verify that cloning creates a distinct Page and RenderTree.
    """

    page = Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )

    cloned_page = page.clone()

    assert cloned_page is not page
    assert cloned_page.id != page.id

    assert cloned_page.identifier != page.identifier

    assert cloned_page.render_tree is not page.render_tree
    assert cloned_page.render_tree.root.id != page.render_tree.root.id

    assert cloned_page.status is PageStatus.DRAFT


def test_page_clone_copies_metadata_independently(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that cloned page metadata is deeply copied.
    """

    page = Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
        metadata={
            "seo": {
                "title": "Home",
            },
        },
    )

    cloned_page = page.clone()

    cloned_page.metadata["seo"]["title"] = "Cloned Home"

    assert page.metadata["seo"]["title"] == "Home"
    assert cloned_page.metadata["seo"]["title"] == "Cloned Home"
