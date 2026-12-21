"""
The HTML of a menu (M12c).

A menu is a list of links, each with up to two levels of links inside it.
The renderer writes a ``menu`` element as::

    <nav class="menu" aria-label="Main menu" id="…">
      <button class="menu__toggle" aria-expanded="false" aria-controls="…-list">Menu</button>
      <ul class="menu__list" id="…-list">
        <li class="menu__item menu__item--has-children menu__item--current-parent">
          <a class="menu__link" href="/services/">Services</a>
          <button class="menu__expand" aria-expanded="false" aria-controls="…-1"
                  aria-label="Services: more links"></button>
          <ul class="menu__submenu" id="…-1">
            <li class="menu__item"><a class="menu__link" href="/services/web/" aria-current="page">Web</a></li>
          </ul>
        </li>
      </ul>
    </nav>

The buttons do nothing without the bundled ``mcms_menu`` plugin; the base
CSS then shows every link (narrow screens) or opens sub-menus on hover and
keyboard focus (wide screens). Links whose page the viewer may not see are
left out.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from html import escape

from mcms.core.access import AccessRule
from mcms.render.safety import is_unsafe_url

#: Deepest level of links (the top level is 1).
MAX_MENU_DEPTH = 3


@dataclass(frozen=True, slots=True)
class MenuLink:
    """One link of a menu, ready to show."""

    label: str
    url: str
    new_tab: bool = False
    children: tuple[MenuLink, ...] = ()
    #: Who may see the link (the access rule of the page it leads to);
    #: ``None`` for everyone.
    rule: AccessRule | None = None


def _path(url: str) -> str:
    """The path of a site URL with a trailing slash; ``""`` for other URLs."""
    if not url.startswith("/") or url.startswith("//"):
        return ""
    path = url.split("#", 1)[0].split("?", 1)[0]
    return path if path.endswith("/") else f"{path}/"


def visible_links(
    links: Sequence[MenuLink], allows: Callable[[AccessRule], bool]
) -> tuple[MenuLink, ...]:
    """Return the links the viewer may see (with their visible children)."""
    shown: list[MenuLink] = []
    for link in links:
        if link.rule is not None and not allows(link.rule):
            continue
        if is_unsafe_url("href", link.url):
            continue
        shown.append(
            MenuLink(
                label=link.label,
                url=link.url,
                new_tab=link.new_tab,
                children=visible_links(link.children, allows),
                rule=link.rule,
            )
        )
    return tuple(shown)


def _is_current(link: MenuLink, current: str) -> bool:
    return bool(current) and _path(link.url) == current


def _holds_current(link: MenuLink, current: str) -> bool:
    return any(
        _is_current(child, current) or _holds_current(child, current)
        for child in link.children
    )


def menu_html(
    links: Sequence[MenuLink],
    *,
    menu_id: str,
    toggle_label: str,
    current_path: str = "",
) -> str:
    """
    Return the inside of a menu's ``<nav>``: its button and its lists.

    ``links`` are the links the viewer may see (:func:`visible_links`);
    ``current_path`` is the path of the page being shown, whose link gets
    ``aria-current="page"``.
    """
    current = _path(current_path) if current_path else ""
    numbers = itertools.count(1)
    list_id = f"{menu_id}-list"
    parts = [
        f'<button type="button" class="menu__toggle" aria-expanded="false" '
        f'aria-controls="{escape(list_id)}">{escape(toggle_label or "Menu")}</button>',
        *_list(links, list_id, "menu__list", menu_id, numbers, current, depth=1),
    ]
    return "".join(parts)


def _list(
    links: Sequence[MenuLink],
    list_id: str,
    css_class: str,
    menu_id: str,
    numbers: Iterator[int],
    current: str,
    *,
    depth: int,
) -> Iterator[str]:
    yield f'<ul class="{css_class}" id="{escape(list_id)}">'
    for link in links:
        children = link.children if depth < MAX_MENU_DEPTH else ()
        classes = ["menu__item"]
        if children:
            classes.append("menu__item--has-children")
        if _holds_current(link, current):
            classes.append("menu__item--current-parent")
        yield f'<li class="{" ".join(classes)}">'
        attributes = f'class="menu__link" href="{escape(link.url, quote=True)}"'
        if _is_current(link, current):
            attributes += ' aria-current="page"'
        if link.new_tab:
            attributes += ' target="_blank" rel="noopener noreferrer"'
        yield f"<a {attributes}>{escape(link.label)}</a>"
        if children:
            sub_id = f"{menu_id}-{next(numbers)}"
            yield (
                f'<button type="button" class="menu__expand" aria-expanded="false" '
                f'aria-controls="{escape(sub_id)}" '
                f'aria-label="{escape(link.label, quote=True)}: more links"></button>'
            )
            yield from _list(
                children,
                sub_id,
                "menu__submenu",
                menu_id,
                numbers,
                current,
                depth=depth + 1,
            )
        yield "</li>"
    yield "</ul>"
