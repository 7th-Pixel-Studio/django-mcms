from mcms_render.tree import RenderTree


class MCMSLayout:
    def __init__(
        self, name: str, identifier: str, render_tree: RenderTree = RenderTree()
    ) -> None:
        self.name = name
        self.identifier = identifier
        self.render_tree = render_tree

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
