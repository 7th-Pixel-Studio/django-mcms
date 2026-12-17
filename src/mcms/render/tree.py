"""
Render tree implementation for django-mcms.

A RenderTree is the aggregate responsible for managing the complete
structure of RenderNodes.

RenderNodes contain component-instance state:

    - Component.
    - Values.
    - Instance-level style.
    - Persistent identity.

RenderTree contains structural state:

    - Root node.
    - Parent relationships.
    - Ordered child relationships.
    - Node registration.

The tree therefore separates node identity from node relationships.

The internal structure is:

    RenderNodeRegistry
        UUID -> RenderNode

    _parent
        child UUID -> parent UUID

    _children
        parent UUID -> ordered list of child UUIDs
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from typing import ClassVar
from uuid import UUID

from mcms.render.exceptions import (
    RenderTreeCycleError,
    RenderTreeRootError,
    RenderTreeValidationError,
)
from mcms.render.node import RenderNode
from mcms.render.protocols import ComponentLookup
from mcms.render.registry import RenderNodeRegistry


class RenderTree:
    """
    Represents and manages a complete RenderNode tree.

    RenderTree is the sole owner of parent/child relationships.

    A tree has exactly one root node. Every other node must be reachable
    from the root through the child relationship index.

    The tree maintains three structural structures:

        _nodes
            Registry containing every RenderNode.

        _parent
            Mapping from child UUID to parent UUID.

        _children
            Mapping from parent UUID to an ordered list of child UUIDs.

    These structures are maintained together by all mutation operations.

    RenderTree also provides full-tree validation through ``validate()``.
    """

    #: Trees are mutable and compared by content, so they are not hashable.
    __hash__: ClassVar[None]  # type: ignore[assignment]

    def __init__(
        self,
        root: RenderNode | None = None,
    ) -> None:
        """
        Create a RenderTree with ``root`` as its root node.

        Parameters
        ----------
        root:
            Root RenderNode. Without one, a new ``empty`` node is used (a new
            node per tree: a shared default would let trees change each other).

        Raises
        ------
        RenderTreeValidationError
            If the root cannot be registered.
        """
        if root is None:
            root = RenderNode("empty")

        self._nodes = RenderNodeRegistry()

        self._parent: dict[
            UUID,
            UUID | None,
        ] = {}

        self._children: dict[
            UUID,
            list[UUID],
        ] = {}

        self._root_id = root.id

        self._nodes.register_node(root)

        self._parent[root.id] = None
        self._children[root.id] = []

        self.validate()

    def __str__(self) -> str:
        return str(
            {
                "parent": self._parent,
                "children": self._children,
                "root_id": self._root_id,
            }
        )

    def clone(self, deep_copy: bool = False) -> RenderTree:
        """
        Create an independent recursive clone of this render tree.

        Each RenderNode is cloned independently, producing a new identifier (unless deep_copy is True).
        An identifier mapping is maintained between the original nodes and
        their corresponding clones.

        The cloned tree is then reconstructed recursively using the original
        tree's child relationships. All nodes and relationships are added to
        the cloned tree through ``add_child()``, which remains responsible
        for maintaining the tree's internal registries and adjacency lists.

        Parameters
        ----------
        deep_copy:
            Boolean that if true retains original identifiers.

        Returns:
            A new RenderTree containing independent clones of every node in
            this tree, with the same structure as the original tree.
        """
        # Clone every node first and create a mapping from each original
        # identifier to the identifier generated for its clone.
        cloned_nodes: dict[UUID, RenderNode] = {}

        for original_node in self._nodes.values():
            cloned_node = original_node.clone(deep_copy)
            cloned_nodes[original_node.id] = cloned_node

        # The root must be cloned first because it is required to construct
        # the new RenderTree.
        cloned_root = cloned_nodes[self.root.id]

        cloned_tree = RenderTree(root=cloned_root)

        def clone_children(original_parent_id: UUID) -> None:
            """
            Recursively clone and attach the children of a node.

            Args:
                original_parent_id:
                    Identifier of the parent node in the original tree.
            """
            cloned_parent = cloned_nodes[original_parent_id]

            for original_child_id in self._children.get(original_parent_id, []):
                cloned_child = cloned_nodes[original_child_id]

                cloned_tree.add_child(
                    parent_id=cloned_parent.id,
                    child=cloned_child,
                )

                clone_children(original_child_id)

        clone_children(self.root.id)

        return cloned_tree

    def insert_tree(
        self,
        parent_id: UUID,
        tree: RenderTree,
        deep_copy: bool = False,
        index: int | None = None,
    ) -> RenderNode:
        """
        Insert a clone of another render tree beneath a node in this tree.

        The root node of the supplied tree becomes a direct child of the
        node identified by ``parent_id``. All descendants of the supplied
        tree are recursively inserted beneath their corresponding cloned
        parents.

        The supplied tree is never modified. Every RenderNode inserted into
        this tree is a clone with a newly generated identifier.

        Args:
            parent_id:
                Identifier of the node in this tree that will become the
                parent of the inserted tree's root.

            tree:
                RenderTree whose contents should be inserted.

            deep_copy:
                Keep the original ids if true.

            index:
                Position among the parent's children; ``None`` appends.

        Returns:
            Root Node of Tree

        Raises:
            KeyError:
                If ``parent_id`` does not exist in this tree.
            ValueError:
                If ``tree`` does not contain a root node.
        """
        # Validate that the destination parent exists before modifying
        # either tree.
        self.get_node(parent_id)

        # Clone the source tree so that none of its RenderNodes are shared
        # with the destination tree.
        cloned_tree = tree.clone(deep_copy=deep_copy)

        # The root of the cloned tree will become the direct child of the
        # requested parent.
        self.insert(
            parent_id=parent_id,
            child=cloned_tree.root,
            index=index,
        )

        def insert_children(original_parent_id: UUID) -> None:
            """
            Recursively insert the descendants of a cloned tree node.

            Args:
                original_parent_id:
                    Identifier of the current parent node in the cloned
                    source tree.
            """
            parent_node = cloned_tree.get_node(original_parent_id)

            for child_id in cloned_tree._children.get(original_parent_id, []):
                child_node = cloned_tree.get_node(child_id)

                self.add_child(
                    parent_id=parent_node.id,
                    child=child_node,
                )

                insert_children(child_id)

        insert_children(cloned_tree.root.id)

        return cloned_tree.root

    # ------------------------------------------------------------------
    # Basic access
    # ------------------------------------------------------------------

    @property
    def root(self) -> RenderNode:
        """
        Return the root RenderNode.
        """
        return self._nodes.get_node(self._root_id)

    @property
    def root_id(self) -> UUID:
        """
        Return the UUID of the root node.
        """
        return self._root_id

    @property
    def nodes(self) -> RenderNodeRegistry:
        """
        Return the RenderNode registry.

        The registry should primarily be used for node lookup. Structural
        changes should be performed through RenderTree methods.
        """
        return self._nodes

    def get_node(
        self,
        node_id: UUID,
    ) -> RenderNode:
        """
        Retrieve a node by UUID.

        Parameters
        ----------
        node_id:
            UUID of the node.

        Returns
        -------
        RenderNode
            Requested node.

        Raises
        ------
        KeyError
            If the node does not exist.
        """
        return self._nodes.get_node(node_id)

    def get_parent(
        self,
        node_id: UUID,
    ) -> RenderNode | None:
        """
        Return the parent of a node.

        The root has no parent.

        Parameters
        ----------
        node_id:
            UUID of the node.

        Returns
        -------
        RenderNode | None
            Parent node, or ``None`` for the root.
        """
        self._ensure_node_exists(node_id)

        parent_id = self._parent[node_id]

        if parent_id is None:
            return None

        return self._nodes.get_node(parent_id)

    def get_children(
        self,
        node_id: UUID,
    ) -> list[RenderNode]:
        """
        Return the children of a node in rendering order.

        Parameters
        ----------
        node_id:
            UUID of the parent node.

        Returns
        -------
        list[RenderNode]
            Ordered child nodes.
        """
        self._ensure_node_exists(node_id)

        return [self._nodes.get_node(child_id) for child_id in self._children[node_id]]

    def iter_children(
        self,
        node_id: UUID,
    ) -> Iterator[RenderNode]:
        """
        Iterate over a node's children in rendering order.
        """
        self._ensure_node_exists(node_id)

        for child_id in self._children[node_id]:
            yield self._nodes.get_node(child_id)

    # ------------------------------------------------------------------
    # Insertion
    # ------------------------------------------------------------------

    def add_child(
        self,
        parent_id: UUID,
        child: RenderNode,
    ) -> None:
        """
        Add a new node as the last child of ``parent_id``.

        This is equivalent to:

            insert(parent_id, child, len(children))

        Parameters
        ----------
        parent_id:
            UUID of the parent.

        child:
            New RenderNode.

        Raises
        ------
        KeyError
            If the parent does not exist.

        RenderTreeValidationError
            If the child is already registered.
        """
        self.insert(
            parent_id=parent_id,
            child=child,
        )

    def insert(
        self,
        parent_id: UUID,
        child: RenderNode,
        index: int | None = None,
    ) -> None:
        """
        Insert a new RenderNode into the tree.

        Parameters
        ----------
        parent_id:
            UUID of the parent node.

        child:
            New RenderNode to insert.

        index:
            Position at which the child should be inserted.

            ``None`` appends the child to the end.

            Negative indexes are not accepted because tree positions
            should be explicit and unambiguous.

        Raises
        ------
        KeyError
            If the parent does not exist.

        RenderTreeValidationError
            If the node is already registered or the index is invalid.
        """
        self._ensure_node_exists(parent_id)

        if str(child.id) in self._nodes:
            raise RenderTreeValidationError(
                f"RenderNode '{child.id}' already belongs to this RenderTree."
            )

        children = self._children[parent_id]

        insertion_index = self._resolve_insert_index(
            index=index,
            length=len(children),
        )

        self._nodes.register_node(child)

        self._parent[child.id] = parent_id
        self._children[child.id] = []

        children.insert(
            insertion_index,
            child.id,
        )

        self.validate()

    def _resolve_insert_index(
        self,
        index: int | None,
        length: int,
    ) -> int:
        """
        Resolve and validate an insertion index.

        Parameters
        ----------
        index:
            Requested index.

        length:
            Current number of children.

        Returns
        -------
        int
            Valid insertion index.

        Raises
        ------
        RenderTreeValidationError
            If the index is negative or exceeds the valid insertion
            position.
        """
        if index is None:
            return length

        if index < 0 or index > length:
            raise RenderTreeValidationError(
                f"Child insertion index '{index}' is out of range. "
                f"Expected a value between 0 and {length}."
            )

        return index

    # ------------------------------------------------------------------
    # Removal
    # ------------------------------------------------------------------

    def remove(
        self,
        node_id: UUID,
    ) -> tuple[RenderNode, ...]:
        """
        Remove a node and its entire descendant subtree.

        The root cannot be removed because a RenderTree must always have
        exactly one root.

        Parameters
        ----------
        node_id:
            UUID of the node to remove.

        Returns
        -------
        tuple[RenderNode, ...]
            Removed nodes in depth-first traversal order.

        Raises
        ------
        KeyError
            If the node does not exist.

        RenderTreeRootError
            If an attempt is made to remove the root.
        """
        self._ensure_node_exists(node_id)

        if node_id == self._root_id:
            raise RenderTreeRootError("The root RenderNode cannot be removed.")

        parent_id = self._parent[node_id]

        if parent_id is None:
            raise RenderTreeValidationError(f"Non-root node '{node_id}' has no parent.")

        removed_ids = self._collect_subtree(node_id)

        self._children[parent_id].remove(node_id)

        removed_nodes: list[RenderNode] = []

        for removed_id in removed_ids:
            removed_nodes.append(
                self._nodes.unregister_node(removed_id),
            )

            del self._parent[removed_id]
            del self._children[removed_id]

        self.validate()

        return tuple(removed_nodes)

    def subtree_ids(self, node_id: UUID) -> list[UUID]:
        """
        Return ``node_id`` and the ids of all its descendants, depth first.

        Raises
        ------
        RenderTreeValidationError
            If the node is not in this tree.
        """
        self._ensure_node_exists(node_id)
        return self._collect_subtree(node_id)

    def subtree(self, node_id: UUID) -> RenderTree:
        """
        Return a new tree holding copies of ``node_id`` and its descendants.

        The copies keep their ids, so the result can be compared with, or
        inserted (with new ids, see :meth:`insert_tree`) into, another tree.
        This tree is not changed.

        Raises
        ------
        RenderTreeValidationError
            If the node is not in this tree.
        """
        self._ensure_node_exists(node_id)
        ids = self._collect_subtree(node_id)
        copies = {
            current: self._nodes.get_node(current).clone(deep_copy=True)
            for current in ids
        }
        result = RenderTree(root=copies[node_id])
        # Depth-first order lists every parent before its children.
        for current in ids[1:]:
            parent_id = self._parent[current]
            if parent_id is not None:  # only the root has no parent
                result.add_child(parent_id=parent_id, child=copies[current])
        return result

    def _collect_subtree(
        self,
        node_id: UUID,
    ) -> list[UUID]:
        """
        Collect a node and all descendants using depth-first traversal.

        Parameters
        ----------
        node_id:
            Root of the subtree.

        Returns
        -------
        list[UUID]
            Node UUIDs in depth-first order.
        """
        result: list[UUID] = []

        def visit(current_id: UUID) -> None:
            result.append(current_id)

            for child_id in self._children[current_id]:
                visit(child_id)

        visit(node_id)

        return result

    # ------------------------------------------------------------------
    # Movement
    # ------------------------------------------------------------------

    def move(
        self,
        node_id: UUID,
        new_parent_id: UUID,
        index: int | None = None,
    ) -> None:
        """
        Move an existing subtree under another parent.

        The complete subtree rooted at ``node_id`` moves together.

        Parameters
        ----------
        node_id:
            UUID of the node being moved.

        new_parent_id:
            UUID of the new parent.

        index:
            New position within the parent's children.

            ``None`` appends the node to the end.

        Raises
        ------
        KeyError
            If either node does not exist.

        RenderTreeRootError
            If the root is moved.

        RenderTreeCycleError
            If the new parent is inside the moved subtree.

        RenderTreeValidationError
            If the requested position is invalid.
        """
        self._ensure_node_exists(node_id)
        self._ensure_node_exists(new_parent_id)

        if node_id == self._root_id:
            raise RenderTreeRootError("The root RenderNode cannot be moved.")

        if node_id == new_parent_id:
            raise RenderTreeCycleError("A RenderNode cannot be moved under itself.")

        if self._is_descendant(
            ancestor_id=node_id,
            node_id=new_parent_id,
        ):
            raise RenderTreeCycleError(
                "A RenderNode cannot be moved under one of its own descendants."
            )

        old_parent_id = self._parent[node_id]

        if old_parent_id is None:
            raise RenderTreeValidationError(f"Non-root node '{node_id}' has no parent.")

        old_children = self._children[old_parent_id]

        old_index = old_children.index(node_id)

        # If moving within the same parent, removing the node first
        # changes the available insertion indexes.
        if old_parent_id == new_parent_id:
            old_children.pop(old_index)

            new_children = old_children

            insertion_index = self._resolve_insert_index(
                index=index,
                length=len(new_children),
            )

            new_children.insert(
                insertion_index,
                node_id,
            )

            self.validate()
            return

        new_children = self._children[new_parent_id]

        insertion_index = self._resolve_insert_index(
            index=index,
            length=len(new_children),
        )

        old_children.pop(old_index)

        new_children.insert(
            insertion_index,
            node_id,
        )

        self._parent[node_id] = new_parent_id

        self.validate()

    # ------------------------------------------------------------------
    # Reordering
    # ------------------------------------------------------------------

    def reorder(
        self,
        node_id: UUID,
        index: int,
    ) -> None:
        """
        Change the position of an existing node among its siblings.

        The node's parent does not change.

        Parameters
        ----------
        node_id:
            UUID of the node to reorder.

        index:
            New zero-based child position.

        Raises
        ------
        KeyError
            If the node does not exist.

        RenderTreeRootError
            If an attempt is made to reorder the root.

        RenderTreeValidationError
            If the index is invalid.
        """
        self._ensure_node_exists(node_id)

        if node_id == self._root_id:
            raise RenderTreeRootError("The root RenderNode cannot be reordered.")

        parent_id = self._parent[node_id]

        if parent_id is None:
            raise RenderTreeValidationError(f"Non-root node '{node_id}' has no parent.")

        siblings = self._children[parent_id]

        current_index = siblings.index(node_id)

        if index < 0 or index >= len(siblings):
            raise RenderTreeValidationError(
                f"Child reorder index '{index}' is out of range. "
                f"Expected a value between 0 and {len(siblings) - 1}."
            )

        if current_index == index:
            return

        siblings.pop(current_index)
        siblings.insert(index, node_id)

        self.validate()

    # ------------------------------------------------------------------
    # Cycle detection
    # ------------------------------------------------------------------

    def would_create_cycle(
        self,
        node_id: UUID,
        new_parent_id: UUID,
    ) -> bool:
        """
        Determine whether moving a node under a parent would create a
        cycle.

        Parameters
        ----------
        node_id:
            Node being moved.

        new_parent_id:
            Proposed parent.

        Returns
        -------
        bool
            ``True`` if the operation would create a cycle.
        """
        self._ensure_node_exists(node_id)
        self._ensure_node_exists(new_parent_id)

        if node_id == new_parent_id:
            return True

        return self._is_descendant(
            ancestor_id=node_id,
            node_id=new_parent_id,
        )

    def _is_descendant(
        self,
        ancestor_id: UUID,
        node_id: UUID,
    ) -> bool:
        """
        Determine whether ``node_id`` occurs below ``ancestor_id``.

        Parameters
        ----------
        ancestor_id:
            Potential ancestor.

        node_id:
            Node being tested.

        Returns
        -------
        bool
            ``True`` when ``node_id`` is a descendant of
            ``ancestor_id``.
        """
        for child_id in self._children[ancestor_id]:
            if child_id == node_id:
                return True

            if self._is_descendant(
                ancestor_id=child_id,
                node_id=node_id,
            ):
                return True

        return False

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate(self, component_registry: ComponentLookup | None = None) -> None:
        """
        Validate the complete structural integrity of the tree.

        With ``component_registry`` every node's values are validated as well
        (see :meth:`validate_values`).

        Validation checks:

        - The root is registered.
        - The root has no parent.
        - Every registered node has a parent entry.
        - Every registered node has a child entry.
        - Every non-root node has exactly one parent.
        - Every parent exists.
        - Every child exists.
        - Parent and child relationships agree.
        - Child UUIDs are unique within each parent.
        - No cycles exist.
        - Every registered node is reachable from the root.

        Raises
        ------
        RenderTreeValidationError
            If any structural invariant is violated.
        """
        registered_ids = {UUID(key) for key in self._nodes.keys()}

        relationship_ids = set(self._parent)
        child_map_ids = set(self._children)

        if self._root_id not in registered_ids:
            raise RenderTreeValidationError("The root node is not registered.")

        if relationship_ids != registered_ids:
            raise RenderTreeValidationError(
                "Parent relationship index does not match the registered nodes."
            )

        if child_map_ids != registered_ids:
            raise RenderTreeValidationError(
                "Child relationship index does not match the registered nodes."
            )

        if self._parent[self._root_id] is not None:
            raise RenderTreeValidationError("The root node must not have a parent.")

        for node_id in registered_ids:
            if node_id == self._root_id:
                continue

            parent_id = self._parent[node_id]

            if parent_id is None:
                raise RenderTreeValidationError(
                    f"Non-root node '{node_id}' has no parent."
                )

            if parent_id not in registered_ids:
                raise RenderTreeValidationError(
                    f"Node '{node_id}' references missing parent '{parent_id}'."
                )

        for parent_id, child_ids in self._children.items():
            if len(child_ids) != len(set(child_ids)):
                raise RenderTreeValidationError(
                    f"Node '{parent_id}' contains duplicate children."
                )

            for child_id in child_ids:
                if child_id not in registered_ids:
                    raise RenderTreeValidationError(
                        f"Node '{parent_id}' references missing child '{child_id}'."
                    )

                if child_id == self._root_id:
                    raise RenderTreeValidationError(
                        "The root node cannot appear as a child."
                    )

                if self._parent[child_id] != parent_id:
                    raise RenderTreeValidationError(
                        f"Parent relationship for '{child_id}' "
                        f"does not agree with its child relationship."
                    )

        visited: set[UUID] = set()
        active: set[UUID] = set()

        def visit(node_id: UUID) -> None:
            if node_id in active:
                raise RenderTreeValidationError(
                    f"Cycle detected involving node '{node_id}'."
                )

            if node_id in visited:
                return

            active.add(node_id)

            for child_id in self._children[node_id]:
                visit(child_id)

            active.remove(node_id)
            visited.add(node_id)

        visit(self._root_id)

        unreachable = registered_ids - visited

        if unreachable:
            raise RenderTreeValidationError(
                "The tree contains nodes that are not reachable "
                f"from the root: {sorted(unreachable)}."
            )

        if component_registry is not None:
            self.validate_values(component_registry)

    def validate_values(
        self,
        component_registry: ComponentLookup,
        node_ids: Iterable[UUID] | None = None,
    ) -> None:
        """
        Validate node values against their components.

        Parameters
        ----------
        component_registry:
            Resolves each node's component.
        node_ids:
            Only these nodes; every node when omitted. The editor passes the
            nodes an operation touched, so an old problem elsewhere in the
            tree does not block an unrelated change.

        Raises
        ------
        RegistryItemNotFoundError
            If a node's component is not registered.
        ComponentValidationError, FieldValidationError, ValueError
            If a node's values do not satisfy its component.
        """
        ids = list(node_ids) if node_ids is not None else list(self._parent)
        for node_id in ids:
            node = self.get_node(node_id)
            component_registry.get(node.component_id).validate_values(node.values)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_node_exists(
        self,
        node_id: UUID,
    ) -> None:
        """
        Ensure that a node exists in the registry.

        Parameters
        ----------
        node_id:
            UUID of the node.

        Raises
        ------
        KeyError
            If the node is not registered.
        """
        if str(node_id) not in self._nodes:
            raise RenderTreeValidationError(
                f"RenderNode '{node_id}' does not exist in this RenderTree."
            )

    @property
    def children_mapping(self) -> Mapping[UUID, list[UUID]]:
        """Parent id to ordered child ids (read-only view; do not mutate)."""
        return self._children

    @property
    def parent_mapping(self) -> Mapping[UUID, UUID | None]:
        """Child id to parent id (read-only view; do not mutate)."""
        return self._parent

    def __eq__(self, value: object) -> bool:
        """Compare root, root values and structure with another tree."""
        if not isinstance(value, RenderTree):
            return NotImplemented

        return (
            self.root.id == value.root.id
            and self.root.component_id == value.root.component_id
            and self.root.values == value.root.values
            and self.root.style == value.root.style
            and self.children_mapping == value.children_mapping
            and self.parent_mapping == value.parent_mapping
        )
