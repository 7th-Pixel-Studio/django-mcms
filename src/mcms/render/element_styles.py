"""
Element styles with states and responsive rules.

An element's own style (``RenderNode.style``) is written as an inline
``style`` attribute when it has only properties. States (``:hover``) and
responsive rules (``@media``) cannot be inline, so a style that has them is
compiled to CSS rules scoped to the element's id (``#pricing:hover``) and
written in one ``<style>`` element after the page's HTML. An id selector also
outranks the theme's class rules, as the inline attribute does.

A rule's text goes inside a ``<style>`` element, where HTML escaping does not
apply, so the style is checked first (:func:`check_element_style`) and the
id is escaped as a CSS identifier.
"""

from __future__ import annotations

from contextvars import ContextVar

from mcms.design.styles.style import Style

#: The rules collected during the render in progress, by selector (an element
#: drawn once per item of a list has one rule, not one per item).
element_rules: ContextVar[dict[str, str] | None] = ContextVar(
    "mcms_render_element_rules", default=None
)

#: Marks the element so tools (and tests) can find it.
STYLE_ELEMENT_ATTRIBUTE = "data-mcms-element-styles"


def needs_rules(style: Style | None) -> bool:
    """Whether ``style`` has states or responsive rules (it cannot be inline)."""
    return style is not None and bool(style.states or style.responsive)


def css_identifier(value: str) -> str:
    """
    Escape ``value`` for use as a CSS identifier (``#<value>``).

    Letters, digits, ``-`` and ``_`` stay; everything else, and a leading
    digit, becomes a hexadecimal escape, as ``CSS.escape`` does. The result
    never contains ``<``, so it cannot end a ``<style>`` element.
    """
    escaped: list[str] = []
    for index, character in enumerate(value):
        if character.isascii() and (character.isalnum() or character in "-_"):
            if index == 0 and character.isdigit():
                escaped.append(f"\\{ord(character):x} ")
            elif index == 1 and character.isdigit() and value[0] == "-":
                escaped.append(f"\\{ord(character):x} ")
            else:
                escaped.append(character)
        else:
            escaped.append(f"\\{ord(character):x} ")
    return "".join(escaped)


def style_element(rules: dict[str, str]) -> str:
    """Return the ``<style>`` element holding ``rules``, or ``""``."""
    if not rules:
        return ""
    css = "\n".join(rules.values())
    return f"\n<style {STYLE_ELEMENT_ATTRIBUTE}>\n{css}\n</style>"
