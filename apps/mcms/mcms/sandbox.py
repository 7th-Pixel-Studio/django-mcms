from mcms_render import RenderNode
from mcms_render import RenderTree


def create_basic_page(component_registry) -> RenderTree:
    container = component_registry.get("container")
    heading = component_registry.get("heading")
    text = component_registry.get("paragraph")
    span = component_registry.get("span")
    button = component_registry.get("button")
    breakline = component_registry.get("break")

    container_node = RenderNode(
        component_id=container.metadata.identifier
    )

    heading_node = RenderNode(
        component_id=heading.metadata.identifier,
        values={
            "level": 1,
            "content": "Welcome to MCMS",
        },
    )

    description_node = RenderNode(
        component_id=heading.metadata.identifier,
        values={
            "level": 4,
            "content": "Description"
        },
    )

    text_node = RenderNode(
        component_id=text.metadata.identifier,
        values={
            "content": "This is a Description"
        }
    )

    span_node = RenderNode(
        component_id=span.metadata.identifier,
        values={
            "content": (
                "This page is being rendered from an MCMS RenderTree."
            ),
        },
    )

    button_node = RenderNode(
        component_id=button.metadata.identifier,
        values={
            "type": "button",
            "content": "Get Started",
        },
    )

    break_node = RenderNode(
        component_id=breakline.metadata.identifier,
    )

    tree = RenderTree(
        root=container_node,
    )

    tree.insert(
        parent_id=container_node.id,
        child=heading_node,
    )

    tree.insert(
        parent_id=container_node.id,
        child=description_node
    )

    tree.insert(
        parent_id=description_node.id,
        child=text_node
    )

    tree.insert(
        parent_id=container_node.id,
        child=span_node,
    )

    tree.insert(
        parent_id=container_node.id,
        child=break_node
    )

    tree.insert(
        parent_id=container_node.id,
        child=button_node,
    )


    tree.validate()

    return tree