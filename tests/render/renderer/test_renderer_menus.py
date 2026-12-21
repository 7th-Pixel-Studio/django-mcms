"""
Menus (M12c): a ``menu`` element shows its site's menu as nested lists,
marks the current page, leaves out links the viewer may not see, and shows
nothing for a menu that does not exist.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

from django.test import RequestFactory

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.access import AccessRule, Audience, Viewer
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.render.menus import MenuLink, menu_html, visible_links
from mcms.render.node import RenderNode
from mcms.render.renderer import SECTION_NOTE_CLASS, Renderer, RenderMode
from mcms.render.tree import RenderTree

LINKS = (
    MenuLink("Home", "/"),
    MenuLink(
        "Services",
        "/services/",
        children=(
            MenuLink("Web", "/services/web/"),
            MenuLink(
                "Apps",
                "/services/apps/",
                children=(MenuLink("Android", "/services/apps/android/"),),
            ),
        ),
    ),
    MenuLink("Members", "/members/", rule=AccessRule(Audience.SIGNED_IN)),
    MenuLink("Blog", "https://blog.example.com/", new_tab=True),
)


class _Menus:
    def __init__(self, **menus: tuple[MenuLink, ...]) -> None:
        self.menus = menus

    def menu(self, identifier: str, /) -> tuple[MenuLink, ...] | None:
        return self.menus.get(identifier)


def _render(
    values: dict[str, Any],
    menus: Any = None,
    *,
    path: str = "/",
    mode: RenderMode = RenderMode.PUBLIC,
    viewer: Viewer | None = None,
) -> tuple[str, MCMSEventCollector]:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, RenderNode("menu", values))
    events = MCMSEventCollector()
    request = RequestFactory().get(path)
    html = Renderer(registry, Mock()).render(
        tree,
        None,
        request,
        event_collector=events,
        mode=mode,
        menus=menus,
        viewer=viewer,
    )
    return html, events


def test_a_menu_element_shows_the_menu() -> None:
    html, events = _render({"menu": "main", "label": "Main menu"}, _Menus(main=LINKS))

    assert "<nav " in html and 'aria-label="Main menu"' in html
    assert 'class="menu__toggle" aria-expanded="false"' in html
    assert '<a class="menu__link" href="/services/web/">Web</a>' in html
    assert 'target="_blank" rel="noopener noreferrer"' in html
    assert not events.events


def test_the_current_page_and_its_parents_are_marked() -> None:
    html, _ = _render(
        {"menu": "main"}, _Menus(main=LINKS), path="/services/apps/android/"
    )

    assert 'href="/services/apps/android/" aria-current="page"' in html
    assert html.count('aria-current="page"') == 1
    assert html.count("menu__item--current-parent") == 2  # Services and Apps


def test_links_to_pages_the_viewer_may_not_see_are_left_out() -> None:
    guest, _ = _render({"menu": "main"}, _Menus(main=LINKS))
    member, _ = _render(
        {"menu": "main"}, _Menus(main=LINKS), viewer=Viewer(signed_in=True)
    )

    assert "Members" not in guest
    assert "Members" in member


def test_a_missing_menu_shows_nothing_but_a_note_in_the_editor() -> None:
    html, events = _render({"menu": "footer"}, _Menus(main=LINKS))
    editor, _ = _render({"menu": "footer"}, _Menus(), mode=RenderMode.EDITOR)

    assert "menu__list" not in html and SECTION_NOTE_CLASS not in html
    assert [event.code for event in events.events] == [EventCode.RENDER_MENU_MISSING]
    assert SECTION_NOTE_CLASS in editor and "footer" in editor


def test_sub_menus_are_numbered_and_controlled_by_their_buttons() -> None:
    html = menu_html(LINKS, menu_id="m", toggle_label="Menu")

    assert 'aria-controls="m-list"' in html and 'id="m-list"' in html
    assert (
        'aria-controls="m-1"' in html and '<ul class="menu__submenu" id="m-1">' in html
    )
    assert 'aria-controls="m-2"' in html and 'id="m-2"' in html
    assert 'aria-label="Services: more links"' in html


def test_text_is_escaped_and_unsafe_links_are_left_out() -> None:
    links = (
        MenuLink('<b>"Hi"</b>', "/a/?x=1&y=2"),
        MenuLink("Bad", "javascript:alert(1)"),
    )

    html = menu_html(
        visible_links(links, lambda rule: True), menu_id="m", toggle_label="<Menu>"
    )

    assert "&lt;b&gt;&quot;Hi&quot;&lt;/b&gt;" in html
    assert 'href="/a/?x=1&amp;y=2"' in html
    assert "javascript" not in html
    assert "&lt;Menu&gt;" in html


def test_links_deeper_than_three_levels_are_not_shown() -> None:
    deep = (
        MenuLink(
            "1",
            "/1/",
            children=(
                MenuLink(
                    "2",
                    "/2/",
                    children=(MenuLink("3", "/3/", children=(MenuLink("4", "/4/"),)),),
                ),
            ),
        ),
    )

    html = menu_html(deep, menu_id="m", toggle_label="Menu")

    assert 'href="/3/"' in html and 'href="/4/"' not in html
