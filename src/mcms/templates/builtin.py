"""The templates that ship with MCMS."""

from __future__ import annotations

from mcms.templates.definitions.cards.feature_cards import create_feature_cards
from mcms.templates.definitions.cards.pricing import create_pricing
from mcms.templates.definitions.cards.testimonials import create_testimonials
from mcms.templates.definitions.content.content_two_column import (
    create_content_two_column,
)
from mcms.templates.definitions.cta.cta_centered import create_cta_centered
from mcms.templates.definitions.cta.cta_split import create_cta_split
from mcms.templates.definitions.footers.footer_basic import create_footer_basic
from mcms.templates.definitions.forms.contact_form import create_contact_form
from mcms.templates.definitions.headers.header_basic import create_header_basic
from mcms.templates.definitions.headers.header_hero import create_header_hero
from mcms.templates.definitions.hero.hero_centered import create_hero_centered
from mcms.templates.definitions.hero.hero_split import create_hero_split
from mcms.templates.definitions.layout.layout_content import create_layout_content
from mcms.templates.definitions.pages.landing_page import create_landing_page
from mcms.templates.definitions.pagination.page_navigation import create_page_navigation
from mcms.templates.definitions.search.search import (
    create_search_box,
    create_search_results,
)
from mcms.templates.registry import TemplateRegistry


def register_builtin_templates(template_registry: TemplateRegistry) -> None:
    """Register every built-in template in ``template_registry``."""
    template_registry.register_template(create_hero_centered())
    template_registry.register_template(create_hero_split())
    template_registry.register_template(create_content_two_column())
    template_registry.register_template(create_cta_centered())
    template_registry.register_template(create_cta_split())
    template_registry.register_template(create_feature_cards())
    template_registry.register_template(create_testimonials())
    template_registry.register_template(create_pricing())
    template_registry.register_template(create_contact_form())
    template_registry.register_template(create_header_basic())
    template_registry.register_template(create_header_hero())
    template_registry.register_template(create_footer_basic())
    template_registry.register_template(create_landing_page())
    template_registry.register_template(create_page_navigation())
    template_registry.register_template(create_layout_content())
    template_registry.register_template(create_search_box())
    template_registry.register_template(create_search_results())
