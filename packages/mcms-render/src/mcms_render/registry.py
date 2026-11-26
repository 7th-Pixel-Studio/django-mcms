"""
Render node registry for django-mcms.

This module provides the registry responsible for storing RenderNode
instances belonging to a render tree.

The registry is intentionally concerned only with node identity and
lookup. It does not manage parent/child relationships or tree traversal.
Those responsibilities belong to RenderTree.
"""

from uuid import UUID

from mcms_core.registry import Registry

from mcms_render.node import RenderNode


class RenderNodeRegistry(Registry[RenderNode]):
    """
    Registry of RenderNode instances.

    A RenderNodeRegistry provides indexed access to the individual
    component instances that make up a RenderTree.

    RenderNode identity is represented by the node's persistent UUID.

    The registry is deliberately independent of tree structure. It does
    not know whether a node is a root, child, parent, or descendant of
    another node.

    RenderTree owns those relationships.

    Conceptually:

        UUID
          │
          ▼
        RenderNode

    The registry therefore answers questions such as:

    - Does a node exist?
    - Which RenderNode has this UUID?
    - What RenderNodes are registered?

    It does not answer:

    - Who is this node's parent?
    - Which nodes are its children?
    - Where does this node appear in the tree?

    Those questions belong to RenderTree.
    """

    def register_node(
        self,
        node: RenderNode,
    ) -> None:
        """
        Register a RenderNode using its persistent UUID.

        Parameters
        ----------
        node:
            RenderNode to register.

        Raises
        ------
        ValueError
            If another RenderNode with the same UUID is already
            registered.
        """
        super().register(
            str(node.id),
            node,
        )

    def unregister_node(
        self,
        node_id: UUID,
    ) -> RenderNode:
        """
        Remove and return a RenderNode from the registry.

        Parameters
        ----------
        node_id:
            Persistent UUID of the node to remove.

        Returns
        -------
        RenderNode
            The removed RenderNode.
        """
        unregistered_node = self.get_node(node_id)
        super().unregister(str(node_id))
        return unregistered_node

    def get_node(
        self,
        node_id: UUID,
    ) -> RenderNode:
        """
        Retrieve a RenderNode by its persistent UUID.

        Parameters
        ----------
        node_id:
            UUID identifying the node.

        Returns
        -------
        RenderNode
            Registered RenderNode.

        Raises
        ------
        KeyError
            If no node with the supplied UUID is registered.
        """
        return super().get(str(node_id))
