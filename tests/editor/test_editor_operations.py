"""
Editor operations validate before anything is saved (M2, review items R5/R6).

``apply_validated_tree_operation`` works on a copy: when an operation fails, or
would leave a node invalid, the original tree is untouched and a 422 error says
why. These tests need no database.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.string.text import TextField
from mcms.core.event_codes import EventCode
from mcms.core.exceptions import RegistryItemNotFoundError
from mcms.design.styles.style import Style
from mcms.editor.endpoints import EndpointError
from mcms.editor.operations import (
    apply_theme_operation,
    apply_validated_tree_operation,
    created_root,
    theme_section_name,
    tree_operation_name,
    tree_state,
)
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree

ROOT = UUID(int=1)
CHILD = UUID(int=2)


def _component(identifier: str, **fields: Any) -> Component:
    return Component(
        metadata=ComponentMetadata(
            identifier=identifier,
            label=identifier,
            description=identifier,
            category="content",
        ),
        html_tag="div",
        fields=fields,
    )


def _registry() -> ComponentRegistry:
    registry = ComponentRegistry()
    registry.register("container", _component("container"))
    registry.register("text", _component("text", content=TextField(name="content")))
    return registry


class _Templates:
    """A template registry with one template, ``card``: container > text."""

    def get(self, name: str) -> Any:
        if name != "card":
            raise RegistryItemNotFoundError(name)
        tree = RenderTree(root=RenderNode("container"))
        tree.add_child(tree.root_id, RenderNode("text", {"content": "Card"}))
        return SimpleNamespace(tree=tree)


def _tree() -> RenderTree:
    tree = RenderTree(root=RenderNode("container", id=ROOT))
    tree.add_child(ROOT, RenderNode("text", {"content": "Hello"}, id=CHILD))
    return tree


def _apply(tree: RenderTree, operation: str, /, **data: Any) -> RenderTree:
    return apply_validated_tree_operation(
        tree,
        operation,
        {"operation": operation, **data},
        component_registry=_registry(),
        template_registry=_Templates(),
    )


def _rejected(tree: RenderTree, operation: str, /, **data: Any) -> EndpointError:
    before = tree.clone(deep_copy=True)
    with pytest.raises(EndpointError) as caught:
        _apply(tree, operation, **data)
    assert tree == before, "a rejected operation must not change the tree"
    assert caught.value.status == 422
    assert caught.value.code == EventCode.EDITOR_OPERATION_INVALID
    return caught.value


# --- Successful operations -----------------------------------------------------


def test_operations_return_a_new_tree_and_leave_the_original_alone() -> None:
    tree = _tree()

    result = _apply(tree, "add_child", componentId="text", parentId=str(ROOT))

    assert len(result.get_children(ROOT)) == 2
    assert len(tree.get_children(ROOT)) == 1


def test_add_template_inserts_the_whole_template() -> None:
    result = _apply(_tree(), "add_template", template="card", parentId=str(CHILD))

    (card,) = result.get_children(CHILD)
    assert [node.values["content"] for node in result.get_children(card.id)] == ["Card"]


def test_update_node_turns_the_style_into_a_style_object() -> None:
    result = _apply(
        _tree(),
        "update_node",
        nodeId=str(CHILD),
        nodeValues={"content": "Changed"},
        style={
            "properties": {"color": "red"},
            "states": {"hover": {"properties": {"color": "blue"}}},
        },
        dataContext=None,
    )

    node = result.get_node(CHILD)
    assert node.values["content"] == "Changed"
    assert node.style == Style(
        properties={"color": "red"},
        states={"hover": Style(properties={"color": "blue"})},
    )
    assert node.data_context is None


def test_update_node_without_style_keeps_the_style() -> None:
    tree = _tree()
    tree.get_node(CHILD).style = Style(properties={"color": "red"})

    result = _apply(tree, "update_node", nodeId=str(CHILD), nodeValues={"content": "x"})

    assert result.get_node(CHILD).style == Style(properties={"color": "red"})


@pytest.mark.parametrize("operation", ["save", "publish"])
def test_save_and_publish_change_nothing(operation: str) -> None:
    tree = _tree()

    assert _apply(tree, operation) == tree


def test_remove_move_and_reorder() -> None:
    tree = _apply(_tree(), "add_child", componentId="container", parentId=str(ROOT))
    second = tree.get_children(ROOT)[1].id

    moved = _apply(tree, "move", nodeId=str(CHILD), newParentId=str(second))
    assert [node.id for node in moved.get_children(second)] == [CHILD]

    reordered = _apply(tree, "reorder", nodeId=str(second), index=0)
    assert reordered.get_children(ROOT)[0].id == second

    removed = _apply(tree, "remove", nodeId=str(CHILD))
    assert [node.id for node in removed.get_children(ROOT)] == [second]


# --- Rejected operations --------------------------------------------------------


def test_unknown_component_is_rejected() -> None:
    error = _rejected(_tree(), "add_child", componentId="nope", parentId=str(ROOT))
    assert "nope" in error.message


def test_unknown_template_is_rejected() -> None:
    _rejected(_tree(), "add_template", template="nope", parentId=str(ROOT))


def test_invalid_values_are_rejected_and_name_the_node() -> None:
    error = _rejected(
        _tree(), "update_node", nodeId=str(CHILD), nodeValues={"no_such_field": 1}
    )
    assert error.node_id == str(CHILD)


def test_changing_a_node_id_is_rejected() -> None:
    _rejected(_tree(), "update_node", nodeId=str(CHILD), nodeValues={"id": str(ROOT)})


def test_missing_keys_are_named() -> None:
    error = _rejected(_tree(), "remove")
    assert "'nodeId'" in error.message


def test_ids_that_are_not_uuids_are_rejected() -> None:
    _rejected(_tree(), "remove", nodeId="not-a-uuid")


def test_tree_rule_violations_are_rejected() -> None:
    _rejected(_tree(), "remove", nodeId=str(ROOT))  # the root cannot be removed
    _rejected(_tree(), "move", nodeId=str(ROOT), newParentId=str(CHILD))


def test_a_non_integer_index_is_rejected() -> None:
    _rejected(_tree(), "reorder", nodeId=str(CHILD), index="0")
    _rejected(_tree(), "reorder", nodeId=str(CHILD), index=True)


def test_badly_shaped_styles_are_rejected() -> None:
    _rejected(_tree(), "update_node", nodeId=str(CHILD), nodeValues={}, style="red")
    _rejected(
        _tree(), "update_node", nodeId=str(CHILD), nodeValues={}, style={"states": 1}
    )


def test_an_old_problem_elsewhere_does_not_block_an_edit() -> None:
    tree = _tree()
    tree.add_child(ROOT, RenderNode("text", {"no_such_field": 1}))  # already broken

    result = _apply(tree, "update_node", nodeId=str(CHILD), nodeValues={"content": "x"})

    assert result.get_node(CHILD).values["content"] == "x"


@pytest.mark.parametrize("operation", [None, "", "drop_table"])
def test_unknown_operations_are_rejected(operation: Any) -> None:
    with pytest.raises(EndpointError) as caught:
        tree_operation_name({"operation": operation})
    assert caught.value.status == 422


# --- Theme operations -------------------------------------------------------------


def _theme() -> Any:
    return SimpleNamespace(tokens=Mock(), breakpoints=Mock(), styles=Mock())


def test_token_add_registers_the_imported_token() -> None:
    theme, importer = _theme(), Mock()

    apply_theme_operation(
        theme,
        "token_add",
        {"identifier": "color-x", "token": {"value": "#fff"}},
        importer=importer,
        save=Mock(),
    )

    importer.import_token.assert_called_once_with("color-x", {"value": "#fff"})
    theme.tokens.register_token.assert_called_once_with(
        importer.import_token.return_value
    )


def test_save_stores_the_working_copy() -> None:
    theme, save = _theme(), Mock()

    apply_theme_operation(theme, "save", {}, importer=Mock(), save=save)

    save.assert_called_once_with(theme)


def test_preview_sections_do_not_save() -> None:
    save = Mock()

    apply_theme_operation(
        _theme(),
        "style",
        {"identifier": "card", "style": {}},
        importer=Mock(),
        save=save,
    )

    save.assert_not_called()


def test_theme_sections_need_an_identifier() -> None:
    with pytest.raises(EndpointError) as caught:
        apply_theme_operation(_theme(), "token", {}, importer=Mock(), save=Mock())
    assert caught.value.status == 422


def test_importer_errors_become_422() -> None:
    importer = Mock()
    importer.import_token.side_effect = ValueError("bad colour")

    with pytest.raises(EndpointError) as caught:
        apply_theme_operation(
            _theme(),
            "token",
            {"identifier": "x", "token": {"type": "color", "value": "#fff"}},
            importer=importer,
            save=Mock(),
        )
    assert "bad colour" in caught.value.message


@pytest.mark.parametrize("value", ["#C2410C", "#c2410c", "#fff", "#ffff", "#11223344"])
def test_valid_colour_tokens_are_applied(value: str) -> None:
    theme = _theme()

    apply_theme_operation(
        theme,
        "token",
        {"identifier": "color.accent", "token": {"type": "color", "value": value}},
        importer=Mock(),
        save=Mock(),
    )

    theme.tokens.update.assert_called_once()


@pytest.mark.parametrize("value", ["#C2", "red", "red; background: url(x)", 12])
def test_invalid_tokens_are_refused_before_the_working_copy_changes(
    value: object,
) -> None:
    """C72: a bad value used to enter the working copy and break later requests."""
    theme = _theme()

    with pytest.raises(EndpointError) as caught:
        apply_theme_operation(
            theme,
            "token",
            {"identifier": "color.accent", "token": {"type": "color", "value": value}},
            importer=Mock(),
            save=Mock(),
        )

    assert caught.value.status == 422
    assert caught.value.message.startswith("color.accent: ")
    theme.tokens.update.assert_not_called()


def test_unknown_theme_sections_are_rejected() -> None:
    with pytest.raises(EndpointError):
        theme_section_name({"section": "delete_everything"})


# --- Duplicate, paste and restore (M5b) -----------------------------------------


def test_duplicate_inserts_a_copy_with_new_ids_after_the_original() -> None:
    tree = _tree()
    tree.add_child(ROOT, RenderNode("text", {"content": "Last"}))

    result = _apply(tree, "duplicate", nodeId=str(CHILD))

    children = list(result.children_mapping[ROOT])
    assert len(children) == 3
    assert children[0] == CHILD
    copy_id = children[1]
    assert copy_id != CHILD
    assert result.get_node(copy_id).values["content"] == "Hello"
    assert created_root(tree, result) == copy_id


def test_duplicate_copies_the_whole_branch() -> None:
    tree = _tree()
    with_card = _apply(tree, "add_template", parentId=str(ROOT), template="card")
    card = created_root(tree, with_card)
    assert card is not None

    result = _apply(with_card, "duplicate", nodeId=str(card))

    copy_id = created_root(with_card, result)
    assert copy_id is not None
    copy_children = result.get_children(copy_id)
    assert [child.values["content"] for child in copy_children] == ["Card"]


def test_the_root_cannot_be_duplicated() -> None:
    error = _rejected(_tree(), "duplicate", nodeId=str(ROOT))
    assert "root" in error.message


def test_paste_inserts_a_copied_tree_with_new_ids() -> None:
    tree = _tree()
    copied = tree_state(tree.subtree(CHILD))

    result = _apply(tree, "paste", parentId=str(ROOT), tree=copied, index=0)

    children = list(result.children_mapping[ROOT])
    assert len(children) == 2
    assert children[1] == CHILD
    assert children[0] != CHILD
    assert result.get_node(children[0]).values["content"] == "Hello"


def test_paste_validates_the_pasted_nodes() -> None:
    tree = _tree()
    fragment = RenderTree(root=RenderNode("text", {"content": 5}))

    error = _rejected(tree, "paste", parentId=str(ROOT), tree=tree_state(fragment))

    assert "invalid values" in error.message


def test_paste_refuses_unknown_components_and_bad_data() -> None:
    tree = _tree()
    unknown = tree_state(RenderTree(root=RenderNode("no-such-component")))

    _rejected(tree, "paste", parentId=str(ROOT), tree=unknown)
    _rejected(tree, "paste", parentId=str(ROOT), tree={"version": 1})
    _rejected(tree, "paste", parentId=str(ROOT), tree=tree_state(tree), index=-1)


def test_restore_brings_back_an_earlier_tree() -> None:
    tree = _tree()
    earlier = tree_state(tree)
    changed = _apply(tree, "remove", nodeId=str(CHILD))

    restored = _apply(changed, "restore", tree=earlier)

    assert restored == tree
    assert restored.get_node(CHILD).values["content"] == "Hello"


def test_restore_must_keep_the_root() -> None:
    other = RenderTree(root=RenderNode("container"))

    error = _rejected(_tree(), "restore", tree=tree_state(other))

    assert "same root" in error.message


def test_restore_validates_changed_nodes_only() -> None:
    tree = _tree()
    # An old problem: the stored node already has an invalid value.
    tree.get_node(CHILD).values["content"] = 5
    unchanged = tree_state(tree)
    assert (
        _apply(tree, "restore", tree=unchanged).get_node(CHILD).values["content"] == 5
    )

    tree.get_node(CHILD).values["content"] = "Fine"
    error = _rejected(tree, "restore", tree=unchanged)
    assert "invalid values" in error.message


def test_created_root_is_none_when_nothing_was_added() -> None:
    tree = _tree()
    assert created_root(tree, _apply(tree, "remove", nodeId=str(CHILD))) is None


def test_the_preview_section_changes_nothing() -> None:
    theme = Mock()
    save = Mock()

    apply_theme_operation(theme, "preview", {}, importer=Mock(), save=save)

    assert theme.mock_calls == []
    save.assert_not_called()
    assert theme_section_name({"section": "preview"}) == "preview"


# --- Element styles are checked when saved (C57) --------------------------------


@pytest.mark.parametrize(
    ("style", "message"),
    [
        ({"properties": {"Margin Top": "1rem"}}, "not a CSS property name"),
        ({"properties": {"color": "red; background: blue"}}, "may not contain"),
        ({"properties": {"background": "url(https://x)"}}, "url() is not allowed"),
        (
            {"states": {"hover}body{x": {"properties": {"color": "#000"}}}},
            "is not a state",
        ),
        (
            {"responsive": {"md) {}": {"properties": {"padding": "1rem"}}}},
            "not a breakpoint name",
        ),
        (
            {"states": {"hover": {"properties": {"color": "</style><script>"}}}},
            "may not contain",
        ),
    ],
)
def test_update_node_refuses_styles_that_are_not_allowed(
    style: dict[str, Any], message: str
) -> None:
    error = _rejected(
        _tree(), "update_node", nodeId=str(CHILD), nodeValues={}, style=style
    )

    assert message in error.message.lower() or message in error.message


def test_update_node_accepts_states_responsive_and_unknown_tokens() -> None:
    result = _apply(
        _tree(),
        "update_node",
        nodeId=str(CHILD),
        nodeValues={},
        style={
            "properties": {"margin-top": "var(--not-in-any-theme)"},
            "states": {"focus-visible": {"properties": {"outline": "2px solid"}}},
            "responsive": {"md": {"properties": {"padding": "2rem"}}},
        },
    )

    style = result.get_node(CHILD).style
    assert style is not None
    assert set(style.states) == {"focus-visible"}
    assert set(style.responsive) == {"md"}
