"""
Unit tests for the RenderTree implementation.

These tests verify the initial structural responsibilities of RenderTree:

- Root node registration.
- RenderNodeRegistry integration.
- Node lookup.
- Parent relationships.
- Child relationships.
- Child ordering.
- Registration of newly added children.
- Duplicate node protection.
- Missing node handling.

Structural mutation operations such as moving, removing and reordering
nodes are intentionally tested separately once those APIs are implemented.
"""

from uuid import UUID, uuid4

import pytest

from mcms.core.exceptions import RegistryItemNotFoundError
from mcms.render.exceptions import (
    RenderTreeCycleError,
    RenderTreeRootError,
    RenderTreeValidationError,
)
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


def create_button(
    value: str = "Button",
) -> RenderNode:
    """
    Create a Button RenderNode for testing.

    Parameters
    ----------
    value:
        Text value assigned to the button.

    Returns
    -------
    RenderNode
        A newly created Button RenderNode.
    """
    return RenderNode(
        component_id="button",
        values={
            "value": value,
            "type": "submit",
        },
    )


def test_tree_registers_root_node() -> None:
    """
    The root node should be registered when the tree is created.
    """
    root = create_button()

    tree = RenderTree(root)

    assert str(root.id) in tree.nodes
    assert tree.get_node(root.id) is root


def test_tree_root_returns_root_node() -> None:
    """
    The root property should return the root RenderNode.
    """
    root = create_button()

    tree = RenderTree(root)

    assert tree.root is root


def test_tree_root_id_returns_root_id() -> None:
    """
    The root_id property should return the persistent identity of the
    root node.
    """
    root = create_button()

    tree = RenderTree(root)

    assert tree.root_id == root.id


def test_root_has_no_parent() -> None:
    """
    The root node should never have a parent.
    """
    root = create_button()

    tree = RenderTree(root)

    assert tree.get_parent(root.id) is None


def test_root_has_empty_children() -> None:
    """
    A newly created tree should initialise the root with no children.
    """
    root = create_button()

    tree = RenderTree(root)

    assert tree.get_children(root.id) == []


def test_nodes_property_returns_render_node_registry() -> None:
    """
    The nodes property should expose the RenderNodeRegistry used by the
    tree.
    """
    root = create_button()

    tree = RenderTree(root)

    assert tree.nodes is not None
    assert str(root.id) in tree.nodes


def test_get_node_returns_registered_node() -> None:
    """
    get_node() should retrieve a registered RenderNode by UUID.
    """
    root = create_button()

    tree = RenderTree(root)

    result = tree.get_node(root.id)

    assert result is root


def test_get_node_raises_for_missing_node() -> None:
    """
    get_node() should raise KeyError when the requested node does not
    exist.
    """
    root = create_button()

    tree = RenderTree(root)

    missing_id = UUID(
        "00000000-0000-0000-0000-000000000000",
    )

    with pytest.raises(RegistryItemNotFoundError):
        tree.get_node(missing_id)


def test_add_child_registers_child() -> None:
    """
    Adding a child should register it in the RenderNodeRegistry.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    assert str(child.id) in tree.nodes
    assert tree.get_node(child.id) is child


def test_add_child_sets_parent_relationship() -> None:
    """
    Adding a child should establish its parent relationship.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    assert tree.get_parent(child.id) is root


def test_add_child_updates_parent_children() -> None:
    """
    Adding a child should add the child's UUID to the parent's ordered
    children collection.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    assert tree.get_children(root.id) == [
        child,
    ]


def test_new_child_has_no_children() -> None:
    """
    A newly added child should initially have an empty child collection.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    assert tree.get_children(child.id) == []


def test_multiple_children_preserve_insertion_order() -> None:
    """
    Children should be returned in the order in which they were added.
    """
    root = create_button()
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(root.id, third)

    assert tree.get_children(root.id) == [
        first,
        second,
        third,
    ]


def test_children_can_have_their_own_children() -> None:
    """
    RenderTree should support recursive component composition.
    """
    root = create_button("Root")
    child = create_button("Child")
    grandchild = create_button("Grandchild")

    tree = RenderTree(root)

    tree.add_child(root.id, child)
    tree.add_child(child.id, grandchild)

    assert tree.get_children(root.id) == [
        child,
    ]

    assert tree.get_children(child.id) == [
        grandchild,
    ]

    assert tree.get_parent(grandchild.id) is child


def test_nested_nodes_are_registered() -> None:
    """
    Every node added to the tree should be available through the
    RenderNodeRegistry regardless of its depth.
    """
    root = create_button("Root")
    child = create_button("Child")
    grandchild = create_button("Grandchild")

    tree = RenderTree(root)

    tree.add_child(root.id, child)
    tree.add_child(child.id, grandchild)

    assert str(root.id) in tree.nodes
    assert str(child.id) in tree.nodes
    assert str(grandchild.id) in tree.nodes


def test_add_child_raises_for_missing_parent() -> None:
    """
    A child cannot be added to a parent that does not exist in the tree.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    missing_parent_id = UUID(
        "00000000-0000-0000-0000-000000000000",
    )

    with pytest.raises(RenderTreeValidationError):
        tree.add_child(
            parent_id=missing_parent_id,
            child=child,
        )


def test_add_child_rejects_duplicate_node() -> None:
    """
    A node that is already registered cannot be added again.
    """
    root = create_button()
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    with pytest.raises(RenderTreeValidationError):
        tree.add_child(
            parent_id=root.id,
            child=child,
        )


def test_add_child_rejects_root_as_child() -> None:
    """
    The existing root node cannot be added as another node in the tree.

    A node already registered in the tree must not be allowed to acquire
    a second structural position.
    """
    root = create_button()

    tree = RenderTree(root)

    with pytest.raises(RenderTreeValidationError):
        tree.add_child(
            parent_id=root.id,
            child=root,
        )


def test_node_can_only_have_one_parent() -> None:
    """
    A RenderNode already belonging to a tree cannot be attached to
    another parent.

    RenderTree owns parent relationships and therefore prevents a node
    from occupying multiple positions in the tree.
    """
    root = create_button("Root")
    first_parent = create_button("First Parent")
    second_parent = create_button("Second Parent")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, first_parent)
    tree.add_child(root.id, second_parent)
    tree.add_child(first_parent.id, child)

    with pytest.raises(RenderTreeValidationError):
        tree.add_child(
            parent_id=second_parent.id,
            child=child,
        )


def test_missing_parent_lookup_raises() -> None:
    """
    get_parent() should raise KeyError for a node that does not exist.
    """
    root = create_button()

    tree = RenderTree(root)

    missing_id = UUID(
        "00000000-0000-0000-0000-000000000000",
    )

    with pytest.raises(RenderTreeValidationError):
        tree.get_parent(missing_id)


def test_missing_children_lookup_raises() -> None:
    """
    get_children() should raise KeyError for a node that does not exist.
    """
    root = create_button()

    tree = RenderTree(root)

    missing_id = UUID(
        "00000000-0000-0000-0000-000000000000",
    )

    with pytest.raises(RenderTreeValidationError):
        tree.get_children(missing_id)


def test_parent_relationship_is_symmetric_with_children() -> None:
    """
    Parent and child indexes should describe the same relationship.

    If child reports parent A, then child must also occur in A's ordered
    children collection.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    parent = tree.get_parent(child.id)
    children = tree.get_children(root.id)

    assert parent is root
    assert child in children


def test_child_relationship_is_symmetric_with_parent() -> None:
    """
    Every child returned by get_children() should report the node as its
    parent.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)

    children = tree.get_children(root.id)

    for child in children:
        assert tree.get_parent(child.id) is root


def test_insert_child_at_beginning() -> None:
    """
    insert() should place a child at the requested position.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.insert(root.id, second, index=0)

    assert tree.get_children(root.id) == [
        second,
        first,
    ]


def test_insert_child_in_middle() -> None:
    """
    insert() should preserve the requested position when inserting
    between existing children.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, third)

    tree.insert(
        root.id,
        second,
        index=1,
    )

    assert tree.get_children(root.id) == [
        first,
        second,
        third,
    ]


def test_insert_without_index_appends_child() -> None:
    """
    insert() without an index should append the child.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.insert(root.id, second)

    assert tree.get_children(root.id) == [
        first,
        second,
    ]


def test_insert_rejects_negative_index() -> None:
    """
    Negative insertion indexes should be rejected.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    with pytest.raises(RenderTreeValidationError):
        tree.insert(
            root.id,
            child,
            index=-1,
        )


def test_insert_rejects_index_beyond_end() -> None:
    """
    Insertion beyond the end of the child collection should fail.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    with pytest.raises(RenderTreeValidationError):
        tree.insert(
            root.id,
            child,
            index=1,
        )


def test_remove_leaf() -> None:
    """
    Removing a leaf should unregister it and remove it from its parent.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    removed = tree.remove(child.id)

    assert removed == (child,)

    assert str(child.id) not in tree.nodes
    assert tree.get_children(root.id) == []


def test_remove_subtree_removes_all_descendants() -> None:
    """
    Removing a node should remove the complete subtree rooted at that
    node.
    """
    root = create_button("Root")
    parent = create_button("Parent")
    child = create_button("Child")
    grandchild = create_button("Grandchild")

    tree = RenderTree(root)

    tree.add_child(root.id, parent)
    tree.add_child(parent.id, child)
    tree.add_child(child.id, grandchild)

    removed = tree.remove(parent.id)

    assert removed == (
        parent,
        child,
        grandchild,
    )

    assert str(parent.id) not in tree.nodes
    assert str(child.id) not in tree.nodes
    assert str(grandchild.id) not in tree.nodes

    assert tree.get_children(root.id) == []


def test_remove_preserves_unrelated_nodes() -> None:
    """
    Removing one subtree should not affect sibling subtrees.
    """
    root = create_button("Root")
    first = create_button("First")
    first_child = create_button("First Child")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(first.id, first_child)
    tree.add_child(root.id, second)

    tree.remove(first.id)

    assert tree.get_children(root.id) == [
        second,
    ]

    assert tree.get_node(second.id) is second


def test_remove_root_raises() -> None:
    """
    The root node cannot be removed.
    """
    root = create_button()

    tree = RenderTree(root)

    with pytest.raises(RenderTreeRootError):
        tree.remove(root.id)


def test_move_node_to_another_parent() -> None:
    """
    move() should change the parent of an existing subtree.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(first.id, child)

    tree.move(
        node_id=child.id,
        new_parent_id=second.id,
    )

    assert tree.get_parent(child.id) is second
    assert tree.get_children(first.id) == []
    assert tree.get_children(second.id) == [
        child,
    ]


def test_move_preserves_subtree() -> None:
    """
    Moving a node should move its descendants with it.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    child = create_button("Child")
    grandchild = create_button("Grandchild")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(first.id, child)
    tree.add_child(child.id, grandchild)

    tree.move(
        node_id=child.id,
        new_parent_id=second.id,
    )

    assert tree.get_parent(child.id) is second
    assert tree.get_parent(grandchild.id) is child
    assert tree.get_children(second.id) == [
        child,
    ]


def test_move_node_to_specific_position() -> None:
    """
    move() should support positioning the moved node among its new
    siblings.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(root.id, third)

    tree.move(
        node_id=third.id,
        new_parent_id=root.id,
        index=0,
    )

    assert tree.get_children(root.id) == [
        third,
        first,
        second,
    ]


def test_move_within_same_parent_reorders_node() -> None:
    """
    Moving a node to its existing parent should simply change its
    position among siblings.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(root.id, third)

    tree.move(
        node_id=third.id,
        new_parent_id=root.id,
        index=0,
    )

    assert tree.get_children(root.id) == [
        third,
        first,
        second,
    ]


def test_move_root_raises() -> None:
    """
    The root node cannot be moved.
    """
    root = create_button()

    tree = RenderTree(root)

    with pytest.raises(RenderTreeRootError):
        tree.move(
            node_id=root.id,
            new_parent_id=root.id,
        )


def test_move_under_self_raises_cycle_error() -> None:
    """
    A node cannot become its own parent.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    with pytest.raises(RenderTreeCycleError):
        tree.move(
            node_id=child.id,
            new_parent_id=child.id,
        )


def test_move_under_descendant_raises_cycle_error() -> None:
    """
    A node cannot be moved beneath one of its descendants.
    """
    root = create_button("Root")
    parent = create_button("Parent")
    child = create_button("Child")
    grandchild = create_button("Grandchild")

    tree = RenderTree(root)

    tree.add_child(root.id, parent)
    tree.add_child(parent.id, child)
    tree.add_child(child.id, grandchild)

    with pytest.raises(RenderTreeCycleError):
        tree.move(
            node_id=parent.id,
            new_parent_id=grandchild.id,
        )


def test_would_create_cycle_detects_self() -> None:
    """
    would_create_cycle() should detect self-parenting.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    assert tree.would_create_cycle(
        child.id,
        child.id,
    )


def test_would_create_cycle_detects_descendant() -> None:
    """
    would_create_cycle() should detect descendant relationships.
    """
    root = create_button("Root")
    parent = create_button("Parent")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, parent)
    tree.add_child(parent.id, child)

    assert tree.would_create_cycle(
        parent.id,
        child.id,
    )


def test_would_create_cycle_returns_false_for_valid_move() -> None:
    """
    would_create_cycle() should return False for a valid move.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)

    assert not tree.would_create_cycle(
        first.id,
        second.id,
    )


def test_reorder_moves_child_to_beginning() -> None:
    """
    reorder() should move a child to the requested position.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(root.id, third)

    tree.reorder(
        third.id,
        0,
    )

    assert tree.get_children(root.id) == [
        third,
        first,
        second,
    ]


def test_reorder_moves_child_to_end() -> None:
    """
    reorder() should support moving a child to the final position.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    third = create_button("Third")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(root.id, third)

    tree.reorder(
        first.id,
        2,
    )

    assert tree.get_children(root.id) == [
        second,
        third,
        first,
    ]


def test_reorder_does_not_change_parent() -> None:
    """
    Reordering should affect only sibling position.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)

    tree.reorder(
        second.id,
        0,
    )

    assert tree.get_parent(second.id) is root


def test_reorder_root_raises() -> None:
    """
    The root cannot be reordered.
    """
    root = create_button()

    tree = RenderTree(root)

    with pytest.raises(RenderTreeRootError):
        tree.reorder(
            root.id,
            0,
        )


def test_reorder_invalid_index_raises() -> None:
    """
    reorder() should reject an index outside the sibling range.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    with pytest.raises(RenderTreeValidationError):
        tree.reorder(
            child.id,
            1,
        )


def test_validate_accepts_valid_tree() -> None:
    """
    validate() should succeed for a structurally valid tree.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")
    nested = create_button("Nested")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(root.id, second)
    tree.add_child(first.id, nested)

    tree.validate()


def test_validate_detects_missing_parent_relationship() -> None:
    """
    validate() should detect a node that has no parent relationship.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    del tree._parent[child.id]

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_validate_detects_missing_child_relationship() -> None:
    """
    validate() should detect a node missing from the child index.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    del tree._children[child.id]

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_validate_detects_parent_child_mismatch() -> None:
    """
    validate() should detect disagreement between the parent and child
    indexes.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    tree._parent[child.id] = None

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_validate_detects_duplicate_child_reference() -> None:
    """
    validate() should detect duplicate child UUIDs.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree.add_child(root.id, child)

    tree._children[root.id].append(child.id)

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_validate_detects_unreachable_node() -> None:
    """
    validate() should detect registered nodes that cannot be reached from
    the root.
    """
    root = create_button("Root")
    child = create_button("Child")

    tree = RenderTree(root)

    tree._nodes.register_node(child)
    tree._parent[child.id] = None
    tree._children[child.id] = []

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_validate_detects_cycle() -> None:
    """
    validate() should detect a cycle in the child relationship graph.
    """
    root = create_button("Root")
    first = create_button("First")
    second = create_button("Second")

    tree = RenderTree(root)

    tree.add_child(root.id, first)
    tree.add_child(first.id, second)

    tree._children[second.id].append(first.id)

    with pytest.raises(RenderTreeValidationError):
        tree.validate()


def test_render_tree_clone_creates_independent_tree() -> None:
    """
    Verify that cloning a RenderTree creates a completely independent
    tree with new RenderNode identifiers while preserving its structure.
    """
    root = create_button()
    child = create_button()
    grandchild = create_button()

    tree = RenderTree(root=root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    tree.add_child(
        parent_id=child.id,
        child=grandchild,
    )

    cloned_tree = tree.clone()

    # The cloned tree must be a different RenderTree instance.
    assert cloned_tree is not tree

    # The cloned root must have a different identifier.
    assert cloned_tree.root.id != tree.root.id

    # The root must still represent the same component.
    assert cloned_tree.root.component_id == tree.root.component_id

    # The cloned tree must contain the same number of nodes.
    assert len(cloned_tree.nodes) == len(tree.nodes)


def test_render_tree_clone_preserves_recursive_structure() -> None:
    """
    Verify that RenderTree.clone() recursively preserves all
    parent-child relationships.
    """
    root = create_button()
    child = create_button()
    grandchild = create_button()

    tree = RenderTree(root=root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    tree.add_child(
        parent_id=child.id,
        child=grandchild,
    )

    cloned_tree = tree.clone()

    cloned_root = cloned_tree.root

    cloned_children = cloned_tree.get_children(cloned_root.id)

    assert len(cloned_children) == 1

    cloned_child = cloned_children[0]

    assert cloned_child.id != child.id

    cloned_grandchildren = cloned_tree.get_children(
        cloned_child.id,
    )

    assert len(cloned_grandchildren) == 1

    cloned_grandchild = cloned_grandchildren[0]

    assert cloned_grandchild.id != grandchild.id


def test_render_tree_clone_generates_unique_ids_for_all_nodes() -> None:
    """
    Verify that every node in a cloned tree receives a new identifier.
    """
    root = create_button()
    child = create_button()
    grandchild = create_button()

    tree = RenderTree(root=root)

    tree.add_child(
        parent_id=root.id,
        child=child,
    )

    tree.add_child(
        parent_id=child.id,
        child=grandchild,
    )

    cloned_tree = tree.clone()

    original_ids = {
        root.id,
        child.id,
        grandchild.id,
    }

    cloned_ids = {
        cloned_tree.root.id,
        *[node.id for node in cloned_tree.get_children(cloned_tree.root.id)],
    }

    cloned_child_id = cloned_tree.get_children(
        cloned_tree.root.id,
    )[0].id

    cloned_ids.update(
        [node.id for node in cloned_tree.get_children(cloned_child_id)],
    )

    assert original_ids.isdisjoint(cloned_ids)


def test_render_tree_insert_tree_inserts_root_under_parent() -> None:
    """
    Verify that the root of an inserted RenderTree becomes a direct
    child of the specified parent.
    """
    main_root = create_button()
    parent = create_button()

    main_tree = RenderTree(root=main_root)

    main_tree.add_child(
        parent_id=main_root.id,
        child=parent,
    )

    source_root = create_button()
    source_child = create_button()

    source_tree = RenderTree(root=source_root)

    source_tree.add_child(
        parent_id=source_root.id,
        child=source_child,
    )

    inserted_root = main_tree.insert_tree(
        parent_id=parent.id,
        tree=source_tree,
    )

    assert inserted_root.id != source_root.id
    assert inserted_root.id in [node.id for node in main_tree.get_children(parent.id)]


def test_render_tree_insert_tree_preserves_recursive_structure() -> None:
    """
    Verify that inserting a RenderTree recursively inserts all of its
    descendants beneath the destination parent.
    """
    main_root = create_button()
    parent = create_button()

    main_tree = RenderTree(root=main_root)

    main_tree.add_child(
        parent_id=main_root.id,
        child=parent,
    )

    source_root = create_button()
    source_child = create_button()
    source_grandchild = create_button()

    source_tree = RenderTree(root=source_root)

    source_tree.add_child(
        parent_id=source_root.id,
        child=source_child,
    )

    source_tree.add_child(
        parent_id=source_child.id,
        child=source_grandchild,
    )

    inserted_root = main_tree.insert_tree(
        parent_id=parent.id,
        tree=source_tree,
    )

    inserted_children = main_tree.get_children(
        inserted_root.id,
    )

    assert len(inserted_children) == 1

    inserted_child = inserted_children[0]

    inserted_grandchildren = main_tree.get_children(
        inserted_child.id,
    )

    assert len(inserted_grandchildren) == 1


def test_render_tree_insert_tree_does_not_modify_source_tree() -> None:
    """
    Verify that inserting a RenderTree does not alter the source tree.
    """
    main_root = create_button()

    main_tree = RenderTree(root=main_root)

    source_root = create_button()
    source_child = create_button()

    source_tree = RenderTree(root=source_root)

    source_tree.add_child(
        parent_id=source_root.id,
        child=source_child,
    )

    original_root_id = source_root.id
    original_child_id = source_child.id

    main_tree.insert_tree(
        parent_id=main_root.id,
        tree=source_tree,
    )

    assert source_tree.root.id == original_root_id
    assert (
        source_tree.root.id
        != main_tree.get_children(
            main_root.id,
        )[0].id
    )

    assert source_child.id == original_child_id


def test_render_tree_insert_tree_does_not_share_nodes() -> None:
    """
    Verify that inserted nodes are clones rather than references to
    nodes belonging to the source tree.
    """
    main_root = create_button()

    main_tree = RenderTree(root=main_root)

    source_root = create_button()

    source_tree = RenderTree(root=source_root)

    inserted_root = main_tree.insert_tree(
        parent_id=main_root.id,
        tree=source_tree,
    )

    assert inserted_root is not source_root
    assert inserted_root.id != source_root.id


def test_render_tree_insert_tree_at_an_index() -> None:
    main_tree = RenderTree(root=RenderNode(component_id="container"))
    first = RenderNode(component_id="text")
    second = RenderNode(component_id="text")
    main_tree.add_child(main_tree.root_id, first)
    main_tree.add_child(main_tree.root_id, second)
    source = RenderTree(root=RenderNode(component_id="image"))

    inserted = main_tree.insert_tree(main_tree.root_id, source, index=1)

    assert main_tree.children_mapping[main_tree.root_id] == [
        first.id,
        inserted.id,
        second.id,
    ]


def test_render_tree_subtree_copies_a_branch_with_its_ids() -> None:
    tree = RenderTree(root=RenderNode(component_id="container"))
    section = RenderNode(component_id="container", values={"label": "Section"})
    heading = RenderNode(component_id="text", values={"content": "Title"})
    other = RenderNode(component_id="text")
    tree.add_child(tree.root_id, section)
    tree.add_child(section.id, heading)
    tree.add_child(tree.root_id, other)

    branch = tree.subtree(section.id)

    assert branch.root_id == section.id
    assert list(branch.children_mapping[section.id]) == [heading.id]
    assert other.id not in branch.parent_mapping
    branch.get_node(heading.id).values["content"] = "Changed"
    assert tree.get_node(heading.id).values["content"] == "Title"


def test_render_tree_subtree_of_an_unknown_node_fails() -> None:
    tree = RenderTree(root=RenderNode(component_id="container"))

    with pytest.raises(RenderTreeValidationError):
        tree.subtree(uuid4())
