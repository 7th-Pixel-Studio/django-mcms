"""
Built-in page templates.

This module defines complete page-level templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_landing_page() -> TemplateDefinition:
    """
    Create the landing page template definition.

    The template is a complete page composition represented by a single
    RenderTree. It does not contain nested templates or nested render trees.

    The resulting RenderTree has the following structure:

        Column
        ├── Header
        │   └── Row
        │       ├── Image
        │       └── Row
        │           ├── Button
        │           ├── Button
        │           ├── Button
        │           └── Button
        │
        ├── Row
        │   ├── Column
        │   │   ├── Heading
        │   │   ├── Text
        │   │   └── Button
        │   └── Image
        │
        ├── Column
        │   ├── Heading
        │   ├── Text
        │   └── Grid
        │       ├── Column
        │       ├── Column
        │       └── Column
        │
        ├── Row
        │   ├── Column
        │   │   ├── Heading
        │   │   └── Text
        │   └── Button
        │
        └── Footer
            └── Row
                ├── Column
                ├── Column
                └── Column

    Returns:
        A fully initialized landing page template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    column_definition = component_registry.get("column")
    row_definition = component_registry.get("row")
    grid_definition = component_registry.get("grid")
    header_definition = component_registry.get("header")
    footer_definition = component_registry.get("footer")
    image_definition = component_registry.get("image")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")

    # ------------------------------------------------------------------
    # Page root
    # ------------------------------------------------------------------

    page = RenderNode(
        component_id=column_definition,
    )

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------

    header = RenderNode(
        component_id=header_definition,
    )

    header_row = RenderNode(
        component_id=row_definition,
    )

    logo = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Site Logo",
        },
    )

    navigation = RenderNode(
        component_id=row_definition,
    )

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

    services = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Services",
        },
    )

    contact = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Contact",
        },
    )

    # ------------------------------------------------------------------
    # Hero
    # ------------------------------------------------------------------

    hero = RenderNode(
        component_id=row_definition,
    )

    hero_content = RenderNode(
        component_id=column_definition,
    )

    hero_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 1,
            "content": "Build Something Amazing",
        },
    )

    hero_text = RenderNode(
        component_id=text_definition,
        values={
            "content": (
                "Create meaningful digital experiences that help your "
                "business grow."
            ),
        },
    )

    hero_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Get Started",
        },
    )

    hero_image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Hero Image",
        },
    )

    # ------------------------------------------------------------------
    # Features
    # ------------------------------------------------------------------

    features = RenderNode(
        component_id=column_definition,
    )

    features_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Why Choose Us",
        },
    )

    features_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Everything you need to move your project forward.",
        },
    )

    features_grid = RenderNode(
        component_id=grid_definition,
    )

    # Feature one.
    feature_one = RenderNode(
        component_id=column_definition,
    )

    feature_one_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Simple",
        },
    )

    feature_one_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "A straightforward experience designed for everyone.",
        },
    )

    # Feature two.
    feature_two = RenderNode(
        component_id=column_definition,
    )

    feature_two_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Powerful",
        },
    )

    feature_two_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Powerful tools that help you accomplish more.",
        },
    )

    # Feature three.
    feature_three = RenderNode(
        component_id=column_definition,
    )

    feature_three_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Reliable",
        },
    )

    feature_three_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "A dependable foundation for your digital presence.",
        },
    )

    # ------------------------------------------------------------------
    # CTA
    # ------------------------------------------------------------------

    cta = RenderNode(
        component_id=row_definition,
    )

    cta_content = RenderNode(
        component_id=column_definition,
    )

    cta_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Ready to Get Started?",
        },
    )

    cta_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Let's build something great together.",
        },
    )

    cta_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Contact Us",
        },
    )

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------

    footer = RenderNode(
        component_id=footer_definition,
    )

    footer_row = RenderNode(
        component_id=row_definition,
    )

    footer_brand = RenderNode(
        component_id=column_definition,
    )

    footer_brand_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Our Company",
        },
    )

    footer_brand_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Creating better digital experiences.",
        },
    )

    footer_company = RenderNode(
        component_id=column_definition,
    )

    footer_company_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Company",
        },
    )

    footer_about = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "About Us",
        },
    )

    footer_services = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Services",
        },
    )

    footer_contact = RenderNode(
        component_id=column_definition,
    )

    footer_contact_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 3,
            "content": "Contact",
        },
    )

    footer_contact_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Contact Us",
        },
    )

    footer_privacy = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Privacy Policy",
        },
    )

    # ------------------------------------------------------------------
    # Build the render tree.
    # ------------------------------------------------------------------

    tree = RenderTree(root=page)

    # Header.
    tree.add_child(
        parent_id=page.id,
        child=header,
    )

    tree.add_child(
        parent_id=header.id,
        child=header_row,
    )

    tree.add_child(
        parent_id=header_row.id,
        child=logo,
    )

    tree.add_child(
        parent_id=header_row.id,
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
        child=contact,
    )

    # Hero.
    tree.add_child(
        parent_id=page.id,
        child=hero,
    )

    tree.add_child(
        parent_id=hero.id,
        child=hero_content,
    )

    tree.add_child(
        parent_id=hero.id,
        child=hero_image,
    )

    tree.add_child(
        parent_id=hero_content.id,
        child=hero_heading,
    )

    tree.add_child(
        parent_id=hero_content.id,
        child=hero_text,
    )

    tree.add_child(
        parent_id=hero_content.id,
        child=hero_button,
    )

    # Features.
    tree.add_child(
        parent_id=page.id,
        child=features,
    )

    tree.add_child(
        parent_id=features.id,
        child=features_heading,
    )

    tree.add_child(
        parent_id=features.id,
        child=features_text,
    )

    tree.add_child(
        parent_id=features.id,
        child=features_grid,
    )

    tree.add_child(
        parent_id=features_grid.id,
        child=feature_one,
    )

    tree.add_child(
        parent_id=features_grid.id,
        child=feature_two,
    )

    tree.add_child(
        parent_id=features_grid.id,
        child=feature_three,
    )

    tree.add_child(
        parent_id=feature_one.id,
        child=feature_one_heading,
    )

    tree.add_child(
        parent_id=feature_one.id,
        child=feature_one_text,
    )

    tree.add_child(
        parent_id=feature_two.id,
        child=feature_two_heading,
    )

    tree.add_child(
        parent_id=feature_two.id,
        child=feature_two_text,
    )

    tree.add_child(
        parent_id=feature_three.id,
        child=feature_three_heading,
    )

    tree.add_child(
        parent_id=feature_three.id,
        child=feature_three_text,
    )

    # CTA.
    tree.add_child(
        parent_id=page.id,
        child=cta,
    )

    tree.add_child(
        parent_id=cta.id,
        child=cta_content,
    )

    tree.add_child(
        parent_id=cta.id,
        child=cta_button,
    )

    tree.add_child(
        parent_id=cta_content.id,
        child=cta_heading,
    )

    tree.add_child(
        parent_id=cta_content.id,
        child=cta_text,
    )

    # Footer.
    tree.add_child(
        parent_id=page.id,
        child=footer,
    )

    tree.add_child(
        parent_id=footer.id,
        child=footer_row,
    )

    tree.add_child(
        parent_id=footer_row.id,
        child=footer_brand,
    )

    tree.add_child(
        parent_id=footer_row.id,
        child=footer_company,
    )

    tree.add_child(
        parent_id=footer_row.id,
        child=footer_contact,
    )

    # Footer brand content.
    tree.add_child(
        parent_id=footer_brand.id,
        child=footer_brand_heading,
    )

    tree.add_child(
        parent_id=footer_brand.id,
        child=footer_brand_text,
    )

    # Footer company links.
    tree.add_child(
        parent_id=footer_company.id,
        child=footer_company_heading,
    )

    tree.add_child(
        parent_id=footer_company.id,
        child=footer_about,
    )

    tree.add_child(
        parent_id=footer_company.id,
        child=footer_services,
    )

    # Footer contact links.
    tree.add_child(
        parent_id=footer_contact.id,
        child=footer_contact_heading,
    )

    tree.add_child(
        parent_id=footer_contact.id,
        child=footer_contact_button,
    )

    tree.add_child(
        parent_id=footer_contact.id,
        child=footer_privacy,
    )

    return TemplateDefinition(
        identifier="landing-page",
        name="Landing Page",
        kind=TemplateKind.PAGE,
        description=(
            "A complete landing page containing a header, hero section, "
            "feature section, call to action, and footer."
        ),
        tree=tree,
    )