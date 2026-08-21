"""
Built-in site structure templates.

This module defines reusable header and footer templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_header_basic() -> TemplateDefinition:
    """
    Create the basic header template definition.

    The resulting RenderTree has the following structure:

        Header
        └── Row
            ├── Image
            └── Row
                ├── Button
                ├── Button
                └── Button

    Returns:
        A fully initialized basic header template definition.
    """

    component_registry = MCMSComponentsConfig.component_registry

    header_definition = component_registry.get("header")
    row_definition = component_registry.get("row")
    image_definition = component_registry.get("image")
    button_definition = component_registry.get("button")

    # Create the header root.
    header = RenderNode(
        component_id=header_definition,
    )

    # Create the main header row.
    row = RenderNode(
        component_id=row_definition,
    )

    # Create the site logo.
    logo = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Site Logo",
        },
    )

    # Create the navigation container.
    navigation = RenderNode(
        component_id=row_definition,
    )

    # Create navigation actions.
    home = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Home",
        },
    )

    about = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "About",
        },
    )

    contact = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Contact",
        },
    )

    tree = RenderTree(root=header)

    tree.add_child(
        parent_id=header.id,
        child=row,
    )

    tree.add_child(
        parent_id=row.id,
        child=logo,
    )

    tree.add_child(
        parent_id=row.id,
        child=navigation,
    )

    tree.add_child(
        parent_id=navigation.id,
        child=home,
    )

    tree.add_child(
        parent_id=navigation.id,
        child=about,
    )

    tree.add_child(
        parent_id=navigation.id,
        child=contact,
    )

    return TemplateDefinition(
        identifier="header-basic",
        name="Header — Basic",
        kind=TemplateKind.SECTION,
        description=(
            "A basic site header containing a logo and a simple "
            "navigation area."
        ),
        tree=tree,
    )