"""
Shared sections (M12b): a ``shared_section`` element shows its site's
published section, rendered with the visitor's data only; a section cannot
hold another; a missing section shows nothing (a note in the editor).
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.access import Viewer
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.render.node import RenderNode
from mcms.render.renderer import SECTION_NOTE_CLASS, Renderer, RenderMode
from mcms.render.tree import RenderTree


def _section(*children: RenderNode) -> RenderTree:
    tree = RenderTree(root=RenderNode("container"))
    for child in children:
        tree.add_child(tree.root_id, child)
    return tree


class _Sections:
    """The site's sections, by identifier; counts lookups."""

    def __init__(self, **trees: RenderTree) -> None:
        self.trees = trees
        self.lookups: list[str] = []

    def section_tree(self, identifier: str, /) -> RenderTree | None:
        self.lookups.append(identifier)
        return self.trees.get(identifier)


def _render(
    page: RenderTree,
    sections: Any = None,
    mode: RenderMode = RenderMode.PUBLIC,
    **options: Any,
) -> tuple[str, MCMSEventCollector]:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    events = MCMSEventCollector()
    html = Renderer(registry, Mock()).render(
        page, None, event_collector=events, mode=mode, sections=sections, **options
    )
    return html, events


def _page(*children: RenderNode) -> RenderTree:
    return _section(*children)


def _codes(events: MCMSEventCollector) -> list[EventCode]:
    return [event.code for event in events.events]


def test_a_shared_section_shows_its_content() -> None:
    sections = _Sections(
        newsletter=_section(RenderNode("paragraph", {"content": "Sign up"}))
    )
    element = RenderNode("shared_section", {"section": "newsletter"})

    html, events = _render(_page(element), sections)

    assert f'id="{element.id}"' in html
    assert 'class="shared_section"' in html
    assert "<p" in html and "Sign up" in html
    assert not events.events


def test_the_same_section_shows_on_every_page_that_places_it() -> None:
    sections = _Sections(cta=_section(RenderNode("paragraph", {"content": "Call us"})))

    first, _ = _render(
        _page(RenderNode("shared_section", {"section": "cta"})), sections
    )
    second, _ = _render(
        _page(
            RenderNode("heading", {"content": "Other"}),
            RenderNode("shared_section", {"section": "cta"}),
        ),
        sections,
    )

    assert "Call us" in first and "Call us" in second


def test_a_section_sees_the_visitor_not_the_page_s_data() -> None:
    sections = _Sections(
        hello=_section(
            RenderNode(
                "paragraph", {"content": "Hi --viewer.name--, page --url.slug--"}
            )
        )
    )
    page = _page(RenderNode("shared_section", {"section": "hello"}))

    html, _ = _render(
        page,
        sections,
        viewer=Viewer(signed_in=True, name="Ada"),
        url_parameters={"slug": "news"},
    )

    assert "Hi Ada, page news" in html


def test_a_section_cannot_hold_another() -> None:
    inner = _section(RenderNode("paragraph", {"content": "Inner"}))
    outer = _section(
        RenderNode("paragraph", {"content": "Outer"}),
        RenderNode("shared_section", {"section": "inner"}),
    )
    sections = _Sections(outer=outer, inner=inner)

    html, events = _render(
        _page(RenderNode("shared_section", {"section": "outer"})), sections
    )

    assert "Outer" in html
    assert "Inner" not in html
    assert _codes(events) == [EventCode.RENDER_SECTION_NESTED]


@pytest.mark.parametrize("identifier", ["", "unknown"])
def test_a_missing_section_shows_nothing_to_visitors(identifier: str) -> None:
    page = _page(RenderNode("shared_section", {"section": identifier}))

    html, events = _render(page, _Sections())

    assert SECTION_NOTE_CLASS not in html
    assert _codes(events) == [EventCode.RENDER_SECTION_MISSING]


def test_the_editor_sees_a_note_for_a_missing_section() -> None:
    page = _page(RenderNode("shared_section", {"section": "draft-only"}))

    html, _ = _render(page, _Sections(), mode=RenderMode.EDITOR)

    assert SECTION_NOTE_CLASS in html
    assert "draft-only" in html


def test_without_a_lookup_sections_show_nothing() -> None:
    html, events = _render(_page(RenderNode("shared_section", {"section": "x"})))

    assert _codes(events) == [EventCode.RENDER_SECTION_MISSING]
    assert "<p" not in html


def test_access_rules_inside_a_section_still_apply() -> None:
    sections = _Sections(
        members=_section(
            RenderNode("paragraph", {"content": "Everyone"}),
            RenderNode("paragraph", {"content": "Staff only", "access": "staff"}),
        )
    )

    html, _ = _render(
        _page(RenderNode("shared_section", {"section": "members"})), sections
    )

    assert "Everyone" in html
    assert "Staff only" not in html
