"""
The CSS of menus (M12c), written into every theme's CSS.

A menu (the ``menu`` component, ``mcms.render.menus``) is a column of links
on narrow screens and a row with drop-down sub-menus from the theme's
``md`` breakpoint (or its first breakpoint, if it has no ``md``). Colours,
spacing, corners and shadows come from the theme's tokens, so menus follow
the theme; a theme style ``menu`` styles the ``<nav>`` itself.

With the bundled ``mcms_menu`` plugin, ``<html>`` gets ``mcms-menu-ready``:
on narrow screens the links then wait behind the menu button and open as a
panel over the page, below the button (``--mcms-menu-top``, kept up to date
by the plugin), without moving the header or the content; the buttons next
to links with sub-menus open them. Without it (or without
JavaScript) narrow screens show every link, and wide screens open sub-menus
on hover and keyboard focus, so a menu always works.
"""

from __future__ import annotations

from typing import Final

from mcms.design.theme import Theme

#: The breakpoint from which menus are a row.
MENU_BREAKPOINT: Final[str] = "md"

#: Used when a theme has no breakpoints.
FALLBACK_QUERY: Final[str] = "(min-width: 48rem)"


def menu_breakpoint_query(theme: Theme) -> str:
    """Return the media query from which ``theme``'s menus are a row."""
    breakpoints = dict(theme.breakpoints.items())
    chosen = breakpoints.get(MENU_BREAKPOINT) or next(iter(breakpoints.values()), None)
    query = getattr(chosen, "query", None)
    return str(query) if query else FALLBACK_QUERY


def menu_css(query: str) -> str:
    """Return the menu rules, with ``query`` as the wide-screen media query."""
    return f"""{_BASE}
@media {query} {{
{_indent(_WIDE)}
}}"""


def _indent(text: str) -> str:
    return "\n".join(f"    {line}" if line else line for line in text.splitlines())


_BASE: Final[str] = """.menu__list,
.menu__submenu {
    list-style: none;
    margin: 0;
    padding: 0;
}
.menu__list {
    display: flex;
    flex-direction: column;
    gap: var(--space-xs);
}
.menu__item {
    position: relative;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
}
.menu__link {
    flex: 1 1 auto;
    display: block;
    padding: var(--space-sm) var(--space-md);
    border-radius: var(--radius-sm);
    color: var(--color-text);
    text-decoration: none;
}
.menu__link:hover {
    color: var(--color-link-hover);
    background: var(--color-surface-alt);
}
.menu__link[aria-current="page"],
.menu__item--current-parent > .menu__link {
    color: var(--color-accent);
    font-weight: var(--font-weight-bold);
}
.menu__toggle,
.menu__expand {
    display: none;
    align-items: center;
    justify-content: center;
    gap: var(--space-xs);
    min-height: var(--size-control-height);
    padding: 0 var(--space-sm);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-sm);
    background: transparent;
    color: var(--color-text);
    font: inherit;
    cursor: pointer;
}
.menu__expand {
    min-width: var(--size-control-height);
    border-color: transparent;
}
.menu__expand::before {
    content: "";
    width: 0.45em;
    height: 0.45em;
    border: solid currentColor;
    border-width: 0 2px 2px 0;
    transform: translateY(-25%) rotate(45deg);
}
.menu__expand[aria-expanded="true"]::before {
    transform: translateY(25%) rotate(-135deg);
}
.menu__link:focus-visible,
.menu__toggle:focus-visible,
.menu__expand:focus-visible {
    outline: 2px solid var(--color-focus);
    outline-offset: 2px;
}
.menu__submenu {
    flex-basis: 100%;
    padding-left: var(--space-md);
}
.mcms-menu-ready .menu__toggle,
.mcms-menu-ready .menu__expand {
    display: inline-flex;
}
.mcms-menu-ready .menu__list:not(.is-open),
.mcms-menu-ready .menu__submenu:not(.is-open) {
    display: none;
}
.mcms-menu-ready .menu__list.is-open {
    position: fixed;
    top: var(--mcms-menu-top, 4rem);
    left: 0;
    right: 0;
    z-index: 30;
    max-height: calc(100dvh - var(--mcms-menu-top, 4rem));
    overflow-y: auto;
    padding: var(--space-sm);
    border-block: var(--border-width) solid var(--color-border);
    background: var(--color-surface);
    box-shadow: var(--shadow-md, var(--shadow-lg));
}"""

_WIDE: Final[str] = """.mcms-menu-ready .menu__toggle {
    display: none;
}
.mcms-menu-ready .menu__list.is-open {
    position: static;
    max-height: none;
    overflow: visible;
    padding: 0;
    border: 0;
    background: transparent;
    box-shadow: none;
}
.menu__list,
.mcms-menu-ready .menu__list:not(.is-open) {
    display: flex;
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
}
.menu__item {
    flex-wrap: nowrap;
}
.menu__list > .menu__item > .menu__submenu {
    position: absolute;
    top: 100%;
    left: 0;
    z-index: 20;
    display: none;
    min-width: 14rem;
    padding: var(--space-xs);
    border: var(--border-width) solid var(--color-border);
    border-radius: var(--radius-md);
    background: var(--color-surface);
    box-shadow: var(--shadow-md, var(--shadow-lg));
}
.menu__list > .menu__item:hover > .menu__submenu,
.menu__list > .menu__item:focus-within > .menu__submenu,
.menu__list > .menu__item > .menu__submenu.is-open {
    display: block;
}
.menu__submenu .menu__item {
    flex-wrap: wrap;
}
.menu__submenu .menu__submenu,
.mcms-menu-ready .menu__submenu .menu__submenu:not(.is-open) {
    display: block;
    position: static;
    padding-left: var(--space-md);
}
.menu__submenu .menu__expand {
    display: none;
}"""
