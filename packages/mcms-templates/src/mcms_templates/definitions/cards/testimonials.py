"""
Built-in testimonial templates.

This module defines reusable testimonial section templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_testimonials() -> TemplateDefinition:
    """
    Create the testimonials template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Column
        ├── Heading
        ├── Text
        └── Grid
            ├── Column
            │   ├── Image
            │   ├── Text
            │   └── Text
            ├── Column
            │   ├── Image
            │   ├── Text
            │   └── Text
            └── Column
                ├── Image
                ├── Text
                └── Text

    Returns:
        A fully initialized testimonials template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    grid_definition = component_registry.get("grid")
    image_definition = component_registry.get("image")

    # Create the root column.
    column = RenderNode(
        component_id=column_definition,
    )

    # Create the section heading.
    heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "What Our Customers Say",
        },
    )

    # Create the section introduction.
    introduction = RenderNode(
        component_id=text_definition,
        values={
            "content": "Hear from people who have experienced our work.",
        },
    )

    # Create the testimonials grid.
    grid = RenderNode(
        component_id=grid_definition,
    )

    # ------------------------------------------------------------------
    # First testimonial
    # ------------------------------------------------------------------

    first_testimonial = RenderNode(
        component_id=column_definition,
    )

    first_image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Jane Doe",
        },
    )

    first_quote = RenderNode(
        component_id=text_definition,
        values={
            "content": (
                "The service was excellent and the entire experience "
                "was smooth from start to finish."
            ),
        },
    )

    first_author = RenderNode(
        component_id=text_definition,
        values={
            "content": "Jane Doe",
        },
    )

    # ------------------------------------------------------------------
    # Second testimonial
    # ------------------------------------------------------------------

    second_testimonial = RenderNode(
        component_id=column_definition,
    )

    second_image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "John Smith",
        },
    )

    second_quote = RenderNode(
        component_id=text_definition,
        values={
            "content": (
                "A professional team that delivered exactly what "
                "we needed."
            ),
        },
    )

    second_author = RenderNode(
        component_id=text_definition,
        values={
            "content": "John Smith",
        },
    )

    # ------------------------------------------------------------------
    # Third testimonial
    # ------------------------------------------------------------------

    third_testimonial = RenderNode(
        component_id=column_definition,
    )

    third_image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Mary Wanjiku",
        },
    )

    third_quote = RenderNode(
        component_id=text_definition,
        values={
            "content": (
                "I would highly recommend their services to anyone "
                "looking for quality and reliability."
            ),
        },
    )

    third_author = RenderNode(
        component_id=text_definition,
        values={
            "content": "Mary Wanjiku",
        },
    )

    # Initialize the render tree with the root column.
    tree = RenderTree(root=column)

    # Add the section heading, introduction, and testimonial grid.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=introduction,
    )

    tree.add_child(
        parent_id=column.id,
        child=grid,
    )

    # Add the testimonials to the grid.
    tree.add_child(
        parent_id=grid.id,
        child=first_testimonial,
    )

    tree.add_child(
        parent_id=grid.id,
        child=second_testimonial,
    )

    tree.add_child(
        parent_id=grid.id,
        child=third_testimonial,
    )

    # Add the first testimonial's contents.
    tree.add_child(
        parent_id=first_testimonial.id,
        child=first_image,
    )

    tree.add_child(
        parent_id=first_testimonial.id,
        child=first_quote,
    )

    tree.add_child(
        parent_id=first_testimonial.id,
        child=first_author,
    )

    # Add the second testimonial's contents.
    tree.add_child(
        parent_id=second_testimonial.id,
        child=second_image,
    )

    tree.add_child(
        parent_id=second_testimonial.id,
        child=second_quote,
    )

    tree.add_child(
        parent_id=second_testimonial.id,
        child=second_author,
    )

    # Add the third testimonial's contents.
    tree.add_child(
        parent_id=third_testimonial.id,
        child=third_image,
    )

    tree.add_child(
        parent_id=third_testimonial.id,
        child=third_quote,
    )

    tree.add_child(
        parent_id=third_testimonial.id,
        child=third_author,
    )

    return TemplateDefinition(
        identifier="testimonials",
        name="Testimonials",
        kind=TemplateKind.SECTION,
        description=(
            "A testimonial section containing an introduction and "
            "three customer testimonials."
        ),
        tree=tree,
    )