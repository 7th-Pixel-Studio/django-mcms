from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind

def create_footer_basic() -> TemplateDefinition:
    """
    Create the basic footer template definition.

    The resulting RenderTree has the following structure:

        Footer
        └── Row
            ├── Column
            │   ├── Image
            │   └── Text
            ├── Column
            │   ├── Heading
            │   ├── Button
            │   └── Button
            └── Column
                ├── Heading
                ├── Button
                └── Button

    Returns:
        A fully initialized basic footer template definition.
    """

    component_registry = MCMSComponentsConfig.component_registry

    footer_definition = component_registry.get("footer")
    row_definition = component_registry.get("row")
    column_definition = component_registry.get("column")
    image_definition = component_registry.get("image")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")

    # Create the footer root.
    footer = RenderNode(
        component_id=footer_definition,
    )

    # Create the footer row.
    row = RenderNode(
        component_id=row_definition,
    )

    # ------------------------------------------------------------------
    # Brand column
    # ------------------------------------------------------------------

    brand_column = RenderNode(
        component_id=column_definition,
    )

    logo = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Site Logo",
        },
    )

    brand_description = RenderNode(
        component_id=text_definition,
        values={
            "content": "A short description about your organization.",
        },
    )

    # ------------------------------------------------------------------
    # Company column
    # ------------------------------------------------------------------

    company_column = RenderNode(
        component_id=column_definition,
    )

    company_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Company",
        },
    )

    about = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "About Us",
        },
    )

    services = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Services",
        },
    )

    # ------------------------------------------------------------------
    # Contact column
    # ------------------------------------------------------------------

    contact_column = RenderNode(
        component_id=column_definition,
    )

    contact_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Contact",
        },
    )

    contact = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Contact Us",
        },
    )

    privacy = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Privacy Policy",
        },
    )

    tree = RenderTree(root=footer)

    # Add the main row to the footer.
    tree.add_child(
        parent_id=footer.id,
        child=row,
    )

    # Add the three footer columns.
    tree.add_child(
        parent_id=row.id,
        child=brand_column,
    )

    tree.add_child(
        parent_id=row.id,
        child=company_column,
    )

    tree.add_child(
        parent_id=row.id,
        child=contact_column,
    )

    # Add brand content.
    tree.add_child(
        parent_id=brand_column.id,
        child=logo,
    )

    tree.add_child(
        parent_id=brand_column.id,
        child=brand_description,
    )

    # Add company links.
    tree.add_child(
        parent_id=company_column.id,
        child=company_heading,
    )

    tree.add_child(
        parent_id=company_column.id,
        child=about,
    )

    tree.add_child(
        parent_id=company_column.id,
        child=services,
    )

    # Add contact links.
    tree.add_child(
        parent_id=contact_column.id,
        child=contact_heading,
    )

    tree.add_child(
        parent_id=contact_column.id,
        child=contact,
    )

    tree.add_child(
        parent_id=contact_column.id,
        child=privacy,
    )

    return TemplateDefinition(
        identifier="footer-basic",
        name="Footer — Basic",
        kind=TemplateKind.SECTION,
        description=(
            "A basic site footer containing branding, company links, "
            "and contact links."
        ),
        tree=tree,
    )