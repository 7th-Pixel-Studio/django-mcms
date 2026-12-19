"""
An element's states and responsive styles are rendered (review item C57).

Before, an element's own style was compiled to its inline ``style``
attribute, which can only hold properties: states and responsive rules were
silently dropped. A style that has them is now compiled to rules for the
element's id, in one ``<style>`` element after the page; a style with only
properties stays inline.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.design.context import DesignContext
from mcms.render.element_styles import STYLE_ELEMENT_ATTRIBUTE, css_identifier
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = (
    Path(__file__).resolve().parents[3]
    / "src"
    / "mcms"
    / "design"
    / "themes"
    / "default-theme.json"
)


@pytest.fixture
def design_context() -> DesignContext:
    manager = design_manager()
    return manager.create_context(manager.importer.import_file(DEFAULT_THEME))


def _render(
    style: dict[str, Any], design_context: DesignContext
) -> tuple[str, RenderNode, MCMSEventCollector]:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    node = RenderNode("button", {"content": "Buy", "type": "button"})
    node.style = RenderTreeSerializer().deserialize_style(style)
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, node)
    events = MCMSEventCollector()
    html = Renderer(registry, Mock()).render(
        tree, design_context, event_collector=events, mode=RenderMode.PUBLIC
    )
    return html, node, events


def test_properties_only_stay_inline(design_context: DesignContext) -> None:
    html, _node, _events = _render(
        {"properties": {"margin-top": "var(--space-xl)"}}, design_context
    )

    assert 'style="margin-top: var(--space-xl);"' in html
    assert STYLE_ELEMENT_ATTRIBUTE not in html


def test_states_and_responsive_become_rules_for_the_element(
    design_context: DesignContext,
) -> None:
    html, node, events = _render(
        {
            "properties": {"color": "#111111"},
            "states": {"hover": {"properties": {"color": "#2563EB"}}},
            "responsive": {"md": {"properties": {"padding": "2rem"}}},
        },
        design_context,
    )
    selector = f"#{css_identifier(str(node.id))}"
    styles = html[html.index(f"<style {STYLE_ELEMENT_ATTRIBUTE}>") :]

    assert "style=" not in html[: html.index("<style")]
    assert f"{selector} {{" in styles
    assert f"{selector}:hover {{" in styles
    assert "@media (min-width: 48rem)" in styles
    assert "padding: 2rem;" in styles
    assert list(events.events) == []


def test_a_style_that_is_not_allowed_writes_no_rules(
    design_context: DesignContext,
) -> None:
    html, _node, events = _render(
        {"states": {"hover": {"properties": {"color": "red}</style><script>x"}}}},
        design_context,
    )

    assert "<script>" not in html
    assert STYLE_ELEMENT_ATTRIBUTE not in html
    assert [event.code for event in events.events] == [EventCode.RENDER_STYLE_FAILED]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("pricing", "pricing"),
        ("1abc", "\\31 abc"),
        ("-1x", "-\\31 x"),
        ("a</style>b", "a\\3c \\2f style\\3e b"),
    ],
)
def test_ids_are_escaped_as_css_identifiers(value: str, expected: str) -> None:
    assert css_identifier(value) == expected
