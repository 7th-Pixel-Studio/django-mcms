from uuid import UUID

from mcms.render.tree import RenderTree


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
        self.name = name
        self.identifier = identifier
        self.site_id = site_id
        self.id = id
        # A fresh tree per layout: a default RenderTree() in the signature would
        # be one object shared by every layout created without a tree.
        self.render_tree = render_tree if render_tree is not None else RenderTree()

    @property
    def content_node(self) -> str | None:
        return MCMSLayout.get_content_node(self.render_tree)

    @staticmethod
    def get_content_node(render_tree: RenderTree):
        for id, node in render_tree.nodes.items():
            if (
                node.component_id == "primary" or node.component_id == "empty"
            ) and "layout-content" in node.values:
                if node.values["layout-content"]:
                    return id
