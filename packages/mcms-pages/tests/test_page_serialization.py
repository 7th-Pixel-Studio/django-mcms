"""
Tests for MCMS page serialization.
"""

from uuid import UUID

import pytest

from mcms_pages import (
    Page,
    PageSerializationError,
    PageSerializer,
    PageStatus,
)


from uuid import UUID
from mcms_render import RenderNode, RenderTree
from mcms_design import Style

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
        )
    )


def create_test_tree() -> RenderTree:
    root = create_root_node()

    return RenderTree(
        root=root,
    )


def create_page(render_tree=create_test_tree()) -> Page:
    """
    Create a representative page for serialization tests.
    """

    return Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        status=PageStatus.PUBLISHED,
        metadata={
            "seo": {
                "title": "Home",
                "description": "Welcome to our website.",
            },
        },
        render_tree=render_tree,
    )


def test_page_to_json_contains_page_fields(render_tree=create_test_tree()) -> None:
    """
    Verify that page-level fields are included in serialized output.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)

    assert data["id"] == str(page.id)
    assert data["identifier"] == page.identifier
    assert data["title"] == page.title
    assert data["slug"] == page.slug
    assert data["path"] == page.path
    assert data["status"] == page.status.value
    assert data["metadata"] == page.metadata
    assert "render_tree" in data


def test_page_to_json_serializes_render_tree(render_tree=create_test_tree()) -> None:
    """
    Verify that the page serialization contains the serialized
    RenderTree.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)

    assert data["render_tree"] is not None


def test_page_from_json_reconstructs_page(render_tree=create_test_tree()) -> None:
    """
    Verify that serialized page data can be reconstructed into a Page.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    restored = PageSerializer().from_json(data)

    assert restored.id == page.id
    assert restored.identifier == page.identifier
    assert restored.title == page.title
    assert restored.slug == page.slug
    assert restored.path == page.path
    assert restored.status is page.status
    assert restored.metadata == page.metadata


def test_page_round_trip_preserves_render_tree(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that serializing and deserializing a Page preserves its
    RenderTree.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    restored = PageSerializer().from_json(data)

    original_nodes = page.render_tree.nodes
    restored_nodes = restored.render_tree.nodes

    assert len(restored_nodes) == len(original_nodes)

    original_components = [
        node.component_id
        for node in original_nodes.values()
    ]

    restored_components = [
        node.component_id
        for node in restored_nodes.values()
    ]

    assert restored_components == original_components


def test_page_round_trip_preserves_metadata(render_tree=create_test_tree()) -> None:
    """
    Verify that nested metadata survives a serialization round trip.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    restored = PageSerializer().from_json(data)

    assert restored.metadata == page.metadata


def test_page_from_json_defaults_metadata(render_tree=create_test_tree()) -> None:
    """
    Verify that missing metadata defaults to an empty dictionary.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    del data["metadata"]

    restored = PageSerializer().from_json(data)

    assert restored.metadata == {}


def test_page_from_json_rejects_invalid_status(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that an invalid page status is rejected.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    data["status"] = "invalid"

    with pytest.raises(PageSerializationError):
        PageSerializer().from_json(data)


def test_page_from_json_rejects_invalid_id(
    render_tree=create_test_tree(),
) -> None:
    """
    Verify that an invalid page UUID is rejected.
    """

    page = create_page(render_tree=create_test_tree())

    data = PageSerializer().to_json(page)
    data["id"] = "not-a-uuid"

    with pytest.raises(PageSerializationError):
        PageSerializer().from_json(data)


def test_page_from_json_rejects_missing_render_tree() -> None:
    """
    Verify that a page cannot be reconstructed without a RenderTree.
    """

    data = {
        "id": str(UUID(int=0)),
        "identifier": "home",
        "title": "Home",
        "slug": "home",
        "path": "/",
        "status": "draft",
        "metadata": {},
    }

    with pytest.raises(PageSerializationError):
        PageSerializer().from_json(data)