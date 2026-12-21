"""
Elements with an access rule (M10): shown only to the viewers it allows,
checked while rendering; the viewer's fields in expressions; and whether a
render depended on the viewer.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.access import EVERYTHING, GUEST, Viewer
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode, RenderReport
from mcms.render.tree import RenderTree

MEMBER = Viewer(signed_in=True, groups=frozenset({"Members"}), name="Ann")


def _tree(*paragraphs: dict[str, Any]) -> RenderTree:
    tree = RenderTree(root=RenderNode("container"))
    for values in paragraphs:
        section = RenderNode("section")
        tree.add_child(tree.root_id, section)
        section.values.update(
            {key: value for key, value in values.items() if key.startswith("access")}
        )
        tree.add_child(
            section.id,
            RenderNode("paragraph", {"content": values["content"]}),
        )
    return tree


def _render(
    tree: RenderTree,
    viewer: Viewer | None,
    mode: RenderMode = RenderMode.PUBLIC,
) -> tuple[str, RenderReport, MCMSEventCollector]:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    report = RenderReport()
    events = MCMSEventCollector()
    html = Renderer(registry, Mock()).render(
        tree, None, event_collector=events, mode=mode, viewer=viewer, report=report
    )
    return html, report, events


TREE = _tree(
    {"content": "For all"},
    {"content": "Teaser", "access": "guests"},
    {"content": "Members news", "access": "groups", "access_groups": "Members"},
    {"content": "Staff notes", "access": "staff"},
)


def test_each_viewer_gets_only_what_they_may_see() -> None:
    guest, _report, _events = _render(TREE, GUEST)
    member, _report, _events = _render(TREE, MEMBER)

    assert "For all" in guest and "Teaser" in guest
    assert "Members news" not in guest and "Staff notes" not in guest
    assert "Members news" in member and "Teaser" not in member
    assert "Staff notes" not in member


def test_no_viewer_means_a_guest() -> None:
    html, _report, _events = _render(TREE, None)

    assert "Teaser" in html and "Members news" not in html


def test_the_editor_sees_everything_and_rules_are_marked() -> None:
    html, _report, _events = _render(TREE, EVERYTHING, RenderMode.EDITOR)

    assert "Members news" in html and "Staff notes" in html
    assert 'data-mcms-access="groups" data-mcms-access-groups="Members"' in html
    assert 'data-mcms-access="guests"' in html


def test_visitors_pages_carry_no_access_marks() -> None:
    html, _report, _events = _render(TREE, MEMBER)

    assert "data-mcms-access" not in html


def test_a_rule_that_is_not_valid_hides_the_element() -> None:
    tree = _tree({"content": "Secret", "access": "groups", "access_groups": ""})

    html, _report, events = _render(tree, MEMBER)

    assert "Secret" not in html
    assert [event.code for event in events.events] == [EventCode.RENDER_ACCESS_INVALID]


def test_viewer_fields_are_readable_in_expressions() -> None:
    tree = _tree({"content": "Hello --viewer.name--, signed in: --viewer.signed_in--"})

    html, report, _events = _render(tree, MEMBER)

    assert "Hello Ann, signed in: True" in html
    assert report.viewer_dependent


def test_a_page_without_rules_or_viewer_fields_is_not_viewer_dependent() -> None:
    _html, report, _events = _render(_tree({"content": "Plain"}), MEMBER)

    assert not report.viewer_dependent


def test_a_rule_makes_the_render_viewer_dependent() -> None:
    _html, report, _events = _render(TREE, GUEST)

    assert report.viewer_dependent
