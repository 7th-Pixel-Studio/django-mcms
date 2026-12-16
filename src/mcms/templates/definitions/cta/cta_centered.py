"""
Built-in call-to-action templates.

This module defines reusable call-to-action section templates for MCMS.
"""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


def create_cta_centered() -> TemplateDefinition:
    """
    Create the centered call-to-action template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Column
        ├── Heading
        ├── Text
        └── Button

    Returns:
        A fully initialized centered call-to-action template definition.
    """

    # Create the root column.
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

    # Initialize the render tree with the column as its root.
    tree = RenderTree(root=column)

    # Add the CTA content to the root column.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=text,
    )

    tree.add_child(
        parent_id=column.id,
        child=button,
    )

    return TemplateDefinition(
        identifier="cta-centered",
        name="CTA — Centered",
        kind=TemplateKind.SECTION,
        description=(
            "A centered call-to-action section containing a heading, "
            "supporting text, and a primary action."
        ),
        tree=tree,
    )
