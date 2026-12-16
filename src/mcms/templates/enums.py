"""
Enumerations used by the MCMS template system.

This module contains the strongly typed enumerations that describe
template-level concepts.
"""

from enum import StrEnum


class TemplateKind(StrEnum):
    """
    Defines the intended scope of an MCMS template.

    A template always contains a RenderTree, but the kind describes
    how that reusable tree is intended to be used.

    COMPONENT
        A reusable composition intended to represent a component-level
        structure, such as a Card, Hero, Pricing Card, or Testimonial.

    SECTION
        A reusable page section composed of multiple components.

    PAGE
        A reusable composition intended to serve as the starting
        structure of a complete page.
    """

    COMPONENT = "component"
    SECTION = "section"
    PAGE = "page"
