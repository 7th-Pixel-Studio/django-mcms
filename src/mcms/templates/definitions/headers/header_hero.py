"""Built-in header with a hero template."""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


def create_header_hero() -> TemplateDefinition:
    """
    Create the hero-oriented header template definition.

    The resulting RenderTree has the following structure:

        Header
        └── Row
            ├── Image
            └── Row
                ├── Button
                ├── Button
                ├── Button
                └── Button

    Returns:
        A fully initialized hero header template definition.
    """

    # Create the header root.
    header = RenderNode(
        component_id="header",
    )

    # Create the main header row.
    row = RenderNode(
        component_id="row",
    )

    # Create the site logo.
    logo = RenderNode(
        component_id="image",
        values={
            "src": "#",
            "alt": "Site Logo",
        },
    )

    # Create the navigation container.
    navigation = RenderNode(
        component_id="row",
    )

    # Create navigation items.
    home = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Home",
        },
    )

    about = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "About",
        },
    )

    services = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Services",
        },
    )

    get_started = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Get Started",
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
        child=services,
    )

    tree.add_child(
        parent_id=navigation.id,
        child=get_started,
    )

    return TemplateDefinition(
        identifier="header-hero",
        name="Header — Hero",
        kind=TemplateKind.SECTION,
        description=(
            "A prominent site header containing branding, navigation, "
            "and a primary call-to-action."
        ),
        tree=tree,
    )
