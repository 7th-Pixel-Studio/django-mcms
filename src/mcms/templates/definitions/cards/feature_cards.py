"""
Built-in feature card templates.

This module defines reusable feature-oriented templates for MCMS.
"""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


def create_feature_cards() -> TemplateDefinition:
    """
    Create the feature cards template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Grid
        ├── Column
        │   ├── Image
        │   ├── Heading
        │   └── Text
        ├── Column
        │   ├── Image
        │   ├── Heading
        │   └── Text
        └── Column
            ├── Image
            ├── Heading
            └── Text

    Returns:
        A fully initialized feature cards template definition.
    """

    # Create the root grid.
    grid = RenderNode(
        component_id="grid",
    )

    # ------------------------------------------------------------------
    # First feature card
    # ------------------------------------------------------------------

    first_card = RenderNode(
        component_id="column",
    )

    first_image = RenderNode(
        component_id="image",
        values={
            "src": "#",
            "alt": "Feature One",
        },
    )

    first_heading = RenderNode(
        component_id="heading",
        values={
            "level": 3,
            "content": "Feature One",
        },
    )

    first_text = RenderNode(
        component_id="paragraph",
        values={
            "content": "Description of the first feature.",
        },
    )

    # ------------------------------------------------------------------
    # Second feature card
    # ------------------------------------------------------------------

    second_card = RenderNode(
        component_id="column",
    )

    second_image = RenderNode(
        component_id="image",
        values={
            "src": "#",
            "alt": "Feature Two",
        },
    )

    second_heading = RenderNode(
        component_id="heading",
        values={
            "level": 3,
            "content": "Feature Two",
        },
    )

    second_text = RenderNode(
        component_id="paragraph",
        values={
            "content": "Description of the second feature.",
        },
    )

    # ------------------------------------------------------------------
    # Third feature card
    # ------------------------------------------------------------------

    third_card = RenderNode(
        component_id="column",
    )

    third_image = RenderNode(
        component_id="image",
        values={
            "src": "#",
            "alt": "Feature Three",
        },
    )

    third_heading = RenderNode(
        component_id="heading",
        values={
            "level": 3,
            "content": "Feature Three",
        },
    )

    third_text = RenderNode(
        component_id="paragraph",
        values={
            "content": "Description of the third feature.",
        },
    )

    # Initialize the render tree with the grid as its root.
    tree = RenderTree(root=grid)

    # Add the three cards to the grid.
    tree.add_child(
        parent_id=grid.id,
        child=first_card,
    )

    tree.add_child(
        parent_id=grid.id,
        child=second_card,
    )

    tree.add_child(
        parent_id=grid.id,
        child=third_card,
    )

    # Add the first card's contents.
    tree.add_child(
        parent_id=first_card.id,
        child=first_image,
    )

    tree.add_child(
        parent_id=first_card.id,
        child=first_heading,
    )

    tree.add_child(
        parent_id=first_card.id,
        child=first_text,
    )

    # Add the second card's contents.
    tree.add_child(
        parent_id=second_card.id,
        child=second_image,
    )

    tree.add_child(
        parent_id=second_card.id,
        child=second_heading,
    )

    tree.add_child(
        parent_id=second_card.id,
        child=second_text,
    )

    # Add the third card's contents.
    tree.add_child(
        parent_id=third_card.id,
        child=third_image,
    )

    tree.add_child(
        parent_id=third_card.id,
        child=third_heading,
    )

    tree.add_child(
        parent_id=third_card.id,
        child=third_text,
    )

    return TemplateDefinition(
        identifier="feature-cards",
        name="Feature Cards",
        kind=TemplateKind.SECTION,
        description=(
            "A three-column feature section containing an image, "
            "heading, and supporting text for each feature."
        ),
        tree=tree,
    )
