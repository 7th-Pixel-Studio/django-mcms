"""Layouts without the database: the content node, and putting a page inside (M7a)."""

from __future__ import annotations

from uuid import UUID

import pytest

from mcms.layouts.exceptions import LayoutContentMissingError, LayoutManagerError
from mcms.layouts.layout import MCMSLayout, default_layout_tree, require_content_node
from mcms.layouts.manager import LayoutManager
from mcms.layouts.registry import LayoutRegistry
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


def _layout(marked: bool = True) -> tuple[MCMSLayout, RenderNode]:
    tree = RenderTree(root=RenderNode("container"))
    header = RenderNode("container", {"label": "Header"})
    content = RenderNode("primary", {"layout-content": marked})
    tree.add_child(tree.root_id, header)
    tree.add_child(tree.root_id, content)
    return MCMSLayout(name="Main", identifier="main", render_tree=tree), content


def _page() -> tuple[RenderTree, RenderNode]:
    tree = RenderTree(root=RenderNode("container"))
    text = RenderNode("paragraph", {"content": "Hello"})
    tree.add_child(tree.root_id, text)
    return tree, text


def test_the_content_node_is_the_marked_primary_node() -> None:
    layout, content = _layout()

    assert layout.content_node == str(content.id)


def test_a_layout_without_a_marked_node_has_no_content_node() -> None:
    layout, _content = _layout(marked=False)

    assert layout.content_node is None
    assert MCMSLayout(name="Empty", identifier="empty").content_node is None


def test_each_layout_gets_its_own_empty_tree() -> None:
    first = MCMSLayout(name="A", identifier="a")
    second = MCMSLayout(name="B", identifier="b")

    assert first.render_tree is not second.render_tree


def test_join_puts_the_page_inside_the_content_node() -> None:
    layout, content = _layout()
    page, text = _page()

    joined = LayoutManager(LayoutRegistry()).join_layout_to_content(layout, page)

    inserted = joined.get_children(content.id)
    assert [node.id for node in inserted] == [page.root_id]
    assert [node.id for node in joined.get_children(page.root_id)] == [text.id]
    # Neither tree is changed.
    assert layout.render_tree.get_children(content.id) == []
    assert page.root_id not in layout.render_tree.parent_mapping
    assert isinstance(UUID(layout.content_node or ""), UUID)


def test_join_needs_a_content_node() -> None:
    layout, _content = _layout(marked=False)
    page, _text = _page()

    with pytest.raises(LayoutManagerError, match="page content node"):
        LayoutManager(LayoutRegistry()).join_layout_to_content(layout, page)


def test_registry_registers_by_identifier() -> None:
    registry = LayoutRegistry()
    layout, _content = _layout()

    registry.register_layout(layout)

    assert registry.get("main") is layout


def test_a_new_layout_holds_only_a_content_node() -> None:
    tree = default_layout_tree()

    content = MCMSLayout.get_content_node(tree)
    assert content is not None
    assert content != str(tree.root_id)
    assert tree.get_node(UUID(content)).component_id == "empty"


def test_a_layout_without_a_content_node_is_refused() -> None:
    layout, _content = _layout(marked=False)

    with pytest.raises(LayoutContentMissingError, match="Layout Data Content"):
        require_content_node(layout.render_tree, "main")
    with pytest.raises(LayoutContentMissingError):
        LayoutManager(LayoutRegistry()).create_new(
            "Main", "main", render_tree=layout.render_tree
        )
