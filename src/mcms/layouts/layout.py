"""The layout: a shared frame that pages are rendered inside."""

from __future__ import annotations

from uuid import UUID

from mcms.render.tree import RenderTree

#: Value that marks the node where a page's content goes.
CONTENT_MARKER = "layout-content"

#: Components that can hold a page's content in a layout.
CONTENT_COMPONENTS = frozenset({"primary", "empty"})


class MCMSLayout:
    """
    A shared page frame (header, footer, …) that pages are shown inside.

    Attributes
    ----------
    name:
        Human-readable name.
    identifier:
        Identifier pages use to refer to the layout; unique within its site.
    render_tree:
        The layout's tree; one node marks where page content goes.
    site_id:
        Id of the Django ``Site`` the layout belongs to. ``None`` means the
        default site (``settings.SITE_ID``) when the layout is stored.
    id:
        The stored layout's id; ``None`` until it has been stored.
    """

    def __init__(
        self,
        name: str,
        identifier: str,
        render_tree: RenderTree | None = None,
        site_id: int | None = None,
        id: UUID | None = None,
    ) -> None:
        """Create a layout (``render_tree`` defaults to a new, empty tree)."""
        self.name = name
        self.identifier = identifier
        self.site_id = site_id
        self.id = id
        # A fresh tree per layout: a default RenderTree() in the signature would
        # be one object shared by every layout created without a tree.
        self.render_tree = render_tree if render_tree is not None else RenderTree()

    @property
    def content_node(self) -> str | None:
        """The id of the node where page content goes, or ``None``."""
        return MCMSLayout.get_content_node(self.render_tree)

    @staticmethod
    def get_content_node(render_tree: RenderTree) -> str | None:
        """
        Return the id of the node marked to hold page content, or ``None``.

        That is a ``primary`` or ``empty`` node whose ``layout-content`` value
        is true; the first one found is used.
        """
        for node_id, node in render_tree.nodes.items():
            if node.component_id in CONTENT_COMPONENTS and node.values.get(
                CONTENT_MARKER
            ):
                return str(node_id)
        return None
