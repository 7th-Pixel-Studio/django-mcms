"""Built-in split call-to-action template."""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


def create_cta_split() -> TemplateDefinition:
    """
    Create the split call-to-action template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Row
        ├── Column
        │   ├── Heading
        │   └── Text
        └── Button

    Returns:
        A fully initialized split call-to-action template definition.
    """

    # Create the root row.
    row = RenderNode(
        component_id="row",
    )

    # Create the content column.
    column = RenderNode(
        component_id="column",
    )

    # Create the CTA heading.
    heading = RenderNode(
        component_id="heading",
        values={
            "level": 2,
            "content": "Ready to Get Started?",
        },
    )

    # Create the supporting text.
    text = RenderNode(
        component_id="paragraph",
        values={
            "content": "Take the next step and get started today.",
        },
    )

    # Create the CTA button.
    button = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Get Started",
        },
    )

    # Initialize the render tree with the row as its root.
    tree = RenderTree(root=row)

    # Add the content column and CTA button to the root row.
    tree.add_child(
        parent_id=row.id,
        child=column,
    )

    tree.add_child(
        parent_id=row.id,
        child=button,
    )

    # Add the heading and supporting text to the content column.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=text,
    )

    return TemplateDefinition(
        identifier="cta-split",
        name="CTA — Split",
        kind=TemplateKind.SECTION,
        description=(
            "A split call-to-action section with supporting content "
            "and an action positioned alongside it."
        ),
        tree=tree,
    )
