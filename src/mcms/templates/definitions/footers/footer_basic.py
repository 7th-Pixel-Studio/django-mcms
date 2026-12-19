"""Built-in basic footer template."""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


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

    # Create the footer root.
    footer = RenderNode(
        component_id="footer",
    )

    # Create the footer row.
    row = RenderNode(
        component_id="row",
    )

    # ------------------------------------------------------------------
    # Brand column
    # ------------------------------------------------------------------

    brand_column = RenderNode(
        component_id="column",
    )

    logo = RenderNode(
        component_id="image",
        values={
            "src": "#",
            "alt": "Site Logo",
        },
    )

    brand_description = RenderNode(
        component_id="paragraph",
        values={
            "content": "A short description about your organization.",
        },
    )

    # ------------------------------------------------------------------
    # Company column
    # ------------------------------------------------------------------

    company_column = RenderNode(
        component_id="column",
    )

    company_heading = RenderNode(
        component_id="heading",
        values={
            "level": 3,
            "content": "Company",
        },
    )

    about = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "About Us",
        },
    )

    services = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Services",
        },
    )

    # ------------------------------------------------------------------
    # Contact column
    # ------------------------------------------------------------------

    contact_column = RenderNode(
        component_id="column",
    )

    contact_heading = RenderNode(
        component_id="heading",
        values={
            "level": 3,
            "content": "Contact",
        },
    )

    contact = RenderNode(
        component_id="button",
        values={
            "type": "button",
            "content": "Contact Us",
        },
    )

    privacy = RenderNode(
        component_id="button",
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
            "A basic site footer containing branding, company links, and contact links."
        ),
        tree=tree,
    )
