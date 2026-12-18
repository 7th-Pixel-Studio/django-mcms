"""Creating, storing and joining layouts."""

from __future__ import annotations

from uuid import UUID

from mcms.layouts.exceptions import LayoutManagerError
from mcms.layouts.layout import MCMSLayout
from mcms.layouts.registry import LayoutRegistry
from mcms.layouts.repository import LayoutRepository
from mcms.render.tree import RenderTree


class LayoutManager:
    """Create, store and delete layouts, and put pages inside them."""

    def __init__(self, layout_registry: LayoutRegistry) -> None:
        """Create the manager with the registry of layouts read so far."""
        self.layout_registry = layout_registry
        self.layout_repository = LayoutRepository()

    def create_new(
        self,
        name: str,
        identifier: str,
        render_tree: RenderTree | None = None,
        site_id: int | None = None,
    ) -> MCMSLayout:
        """
        Create, store and register a new layout.

        Parameters
        ----------
        name:
            Human-readable name.
        identifier:
            Unique identifier; pages refer to the layout by it.
        render_tree:
            The layout's tree. A new empty tree is created when omitted (a
            shared default tree would make every such layout the same object).
        site_id:
            The layout's site; defaults to ``settings.SITE_ID``.

        Raises
        ------
        LayoutManagerError
            If a layout with this identifier already exists.
        """
        if self.layout_repository.get(identifier, site_id) is not None:
            raise LayoutManagerError(
                f"A layout with the identifier '{identifier}' already exists."
            )

        layout: MCMSLayout = MCMSLayout(
            name=name,
            identifier=identifier,
            render_tree=render_tree if render_tree is not None else RenderTree(),
            site_id=site_id,
        )
        return self.layout_repository.create(layout)

    def load(self, site_id: int | None = None) -> None:
        """
        Register the stored layouts of one site in the in-memory registry.

        The registry is a convenience for code that lists layouts; the
        database stays the source of truth (the runtime always reads from it).
        Safe to call more than once. Database errors are raised as-is.
        """
        for layout in self.layout_repository.get_all(site_id):
            if layout.identifier not in self.layout_registry:
                self.layout_registry.register_layout(layout)

    def update(self, layout: MCMSLayout) -> None:
        """Store changes to a layout (and refresh the registry if it holds it)."""
        self.layout_repository.update(layout)
        if layout.identifier in self.layout_registry:
            self.layout_registry.update(layout.identifier, layout)

    def delete(self, identifier: str, site_id: int | None = None) -> None:
        """Delete a layout from a site."""
        self.layout_repository.delete(identifier, site_id)
        if identifier in self.layout_registry:
            self.layout_registry.unregister(identifier)

    def join_layout_to_content(
        self, layout: MCMSLayout, render_tree: RenderTree
    ) -> RenderTree:
        """
        Return a new tree: the layout with ``render_tree`` inside its content node.

        Neither tree is changed. The page's nodes keep their ids, so the
        editor and data bindings still find them.

        Raises
        ------
        LayoutManagerError
            If the layout has no content node.
        """
        new_render_tree = layout.render_tree.clone(deep_copy=True)
        content_node_id = MCMSLayout.get_content_node(new_render_tree)

        if content_node_id is None:
            raise LayoutManagerError(
                f"The layout {layout.identifier!r} has no content node, so a page "
                "cannot be shown inside it."
            )
        new_render_tree.insert_tree(UUID(content_node_id), render_tree, deep_copy=True)
        return new_render_tree
