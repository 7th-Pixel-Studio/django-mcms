"""
RenderTree changes made in M2.

* Trees made without a root no longer share one root node.
* Comparing a tree with something else is ``False``, not an exception.
* ``validate_values`` can check only some nodes, as the editor needs.
* ``subtree_ids`` lists a node and its descendants.
"""

from __future__ import annotations

from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.exceptions import ComponentValidationError
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.string.text import TextField
from mcms.render.exceptions import RenderTreeValidationError
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree

ROOT = UUID(int=1)
GOOD = UUID(int=2)
BAD = UUID(int=3)
GRANDCHILD = UUID(int=4)


def _registry() -> ComponentRegistry:
    registry = ComponentRegistry()
    for identifier, fields in (
        ("container", {}),
        ("text", {"content": TextField(name="content")}),
    ):
        registry.register(
            identifier,
            Component(
                metadata=ComponentMetadata(
                    identifier=identifier,
                    label=identifier,
                    description=identifier,
                    category="content",
                ),
                html_tag="div",
                fields=fields,
            ),
        )
    return registry


def _tree() -> RenderTree:
    tree = RenderTree(root=RenderNode("container", id=ROOT))
    tree.add_child(ROOT, RenderNode("text", {"content": "ok"}, id=GOOD))
    tree.add_child(ROOT, RenderNode("text", {"no_such_field": 1}, id=BAD))
    tree.add_child(GOOD, RenderNode("text", {"content": "deep"}, id=GRANDCHILD))
    return tree


def test_trees_without_a_root_do_not_share_one() -> None:
    first, second = RenderTree(), RenderTree()

    first.root.values["content"] = "changed"

    assert first.root is not second.root
    assert "content" not in second.root.values


def test_comparing_with_another_type_is_false() -> None:
    assert (RenderTree() == "tree") is False


def test_trees_are_not_hashable() -> None:
    with pytest.raises(TypeError):
        hash(RenderTree())


def test_validate_values_checks_only_the_given_nodes() -> None:
    tree = _tree()

    tree.validate_values(_registry(), [GOOD])  # the bad node is not checked

    with pytest.raises(ComponentValidationError):
        tree.validate_values(_registry(), [BAD])


def test_validate_values_checks_every_node_by_default() -> None:
    with pytest.raises(ComponentValidationError):
        _tree().validate_values(_registry())


def test_validate_with_a_registry_still_checks_values() -> None:
    with pytest.raises(ComponentValidationError):
        _tree().validate(_registry())


def test_subtree_ids_lists_a_node_and_its_descendants() -> None:
    assert _tree().subtree_ids(GOOD) == [GOOD, GRANDCHILD]


def test_subtree_ids_of_an_unknown_node_raises() -> None:
    with pytest.raises(RenderTreeValidationError):
        _tree().subtree_ids(UUID(int=99))
