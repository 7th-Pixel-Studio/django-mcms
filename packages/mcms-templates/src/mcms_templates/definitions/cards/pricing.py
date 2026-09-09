"""
Built-in pricing templates.

This module defines reusable pricing section templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_pricing() -> TemplateDefinition:
    """
    Create the pricing template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Grid
        ├── Column
        │   ├── Heading
        │   ├── Text
        │   ├── Text
        │   └── Button
        ├── Column
        │   ├── Heading
        │   ├── Text
        │   ├── Text
        │   └── Button
        └── Column
            ├── Heading
            ├── Text
            ├── Text
            └── Button

    Returns:
        A fully initialized pricing template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    grid_definition = component_registry.get("grid")
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")

    # Create the root grid.
    grid = RenderNode(
        component_id=grid_definition,
    )

    # ------------------------------------------------------------------
    # Basic plan
    # ------------------------------------------------------------------

    basic_plan = RenderNode(
        component_id=column_definition,
    )

    basic_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Basic",
        },
    )

    basic_price = RenderNode(
        component_id=text_definition,
        values={
            "content": "KSh 5,000",
        },
    )

    basic_description = RenderNode(
        component_id=text_definition,
        values={
            "content": "Essential features for getting started.",
        },
    )

    basic_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Choose Basic",
        },
    )

    # ------------------------------------------------------------------
    # Professional plan
    # ------------------------------------------------------------------

    professional_plan = RenderNode(
        component_id=column_definition,
    )

    professional_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Professional",
        },
    )

    professional_price = RenderNode(
        component_id=text_definition,
        values={
            "content": "KSh 10,000",
        },
    )

    professional_description = RenderNode(
        component_id=text_definition,
        values={
            "content": "Advanced features for growing businesses.",
        },
    )

    professional_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Choose Professional",
        },
    )

    # ------------------------------------------------------------------
    # Premium plan
    # ------------------------------------------------------------------

    premium_plan = RenderNode(
        component_id=column_definition,
    )

    premium_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Premium",
        },
    )

    premium_price = RenderNode(
        component_id=text_definition,
        values={
            "content": "KSh 20,000",
        },
    )

    premium_description = RenderNode(
        component_id=text_definition,
        values={
            "content": "Complete features for established businesses.",
        },
    )

    premium_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Choose Premium",
        },
    )

    # Initialize the render tree with the pricing grid as its root.
    tree = RenderTree(root=grid)

    # Add the pricing plans to the grid.
    tree.add_child(
        parent_id=grid.id,
        child=basic_plan,
    )

    tree.add_child(
        parent_id=grid.id,
        child=professional_plan,
    )

    tree.add_child(
        parent_id=grid.id,
        child=premium_plan,
    )

    # Add the basic plan contents.
    tree.add_child(
        parent_id=basic_plan.id,
        child=basic_heading,
    )

    tree.add_child(
        parent_id=basic_plan.id,
        child=basic_price,
    )

    tree.add_child(
        parent_id=basic_plan.id,
        child=basic_description,
    )

    tree.add_child(
        parent_id=basic_plan.id,
        child=basic_button,
    )

    # Add the professional plan contents.
    tree.add_child(
        parent_id=professional_plan.id,
        child=professional_heading,
    )

    tree.add_child(
        parent_id=professional_plan.id,
        child=professional_price,
    )

    tree.add_child(
        parent_id=professional_plan.id,
        child=professional_description,
    )

    tree.add_child(
        parent_id=professional_plan.id,
        child=professional_button,
    )

    # Add the premium plan contents.
    tree.add_child(
        parent_id=premium_plan.id,
        child=premium_heading,
    )

    tree.add_child(
        parent_id=premium_plan.id,
        child=premium_price,
    )

    tree.add_child(
        parent_id=premium_plan.id,
        child=premium_description,
    )

    tree.add_child(
        parent_id=premium_plan.id,
        child=premium_button,
    )

    return TemplateDefinition(
        identifier="pricing",
        name="Pricing",
        kind=TemplateKind.SECTION,
        description=(
            "A three-column pricing section containing basic, "
            "professional, and premium plans."
        ),
        tree=tree,
    )