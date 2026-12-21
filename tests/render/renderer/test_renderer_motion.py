"""
Element animations and effects (M8).

An element's animation (its ``motion`` values) is written as the class
``mcms-motion``, its trigger as ``data-mcms-motion`` and its name, duration
and delay as CSS custom properties; the theme's CSS plays it. An element's
effects become ``effect-<name>`` classes. Anything the theme does not have,
or a duration that is not one, is left out with a warning.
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
from mcms.design.styles.style import Style
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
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
    design_context: DesignContext | None,
    values: dict[str, Any] | None = None,
    style: Style | None = None,
) -> tuple[str, MCMSEventCollector]:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    node = RenderNode("paragraph", {"content": "Hello", **(values or {})})
    if style is not None:
        node.style = style
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, node)
    events = MCMSEventCollector()
    html = Renderer(registry, Mock()).render(
        tree, design_context, event_collector=events, mode=RenderMode.PUBLIC
    )
    return html, events


def _codes(events: MCMSEventCollector) -> list[EventCode]:
    return [event.code for event in events.events]


def test_an_animation_is_written_as_a_class_a_trigger_and_custom_properties(
    design_context: DesignContext,
) -> None:
    html, events = _render(
        design_context,
        {
            "motion": "rise-in",
            "motion_trigger": "load",
            "motion_duration": "0.8s",
            "motion_delay": "150ms",
        },
    )

    assert 'class="paragraph mcms-motion"' in html
    assert 'data-mcms-motion="load"' in html
    assert (
        'style="--mcms-motion-name: rise-in; --mcms-motion-duration: 0.8s; '
        '--mcms-motion-delay: 150ms;"'
    ) in html
    assert not list(events.events)


def test_the_trigger_defaults_to_in_view(design_context: DesignContext) -> None:
    html, _events = _render(design_context, {"motion": "fade-in"})

    assert 'data-mcms-motion="in-view"' in html


def test_no_animation_writes_nothing(design_context: DesignContext) -> None:
    html, events = _render(design_context, {"motion": ""})

    assert "mcms-motion" not in html
    assert "style=" not in html.split("<p", 1)[1].split(">", 1)[0]
    assert not list(events.events)


def test_an_animation_the_theme_lacks_is_left_out_with_a_warning(
    design_context: DesignContext,
) -> None:
    html, events = _render(design_context, {"motion": "wobble"})

    assert "mcms-motion" not in html
    assert _codes(events) == [EventCode.RENDER_MOTION_IGNORED]


def test_a_bad_duration_is_left_out_but_the_animation_plays(
    design_context: DesignContext,
) -> None:
    html, events = _render(
        design_context,
        {"motion": "fade-in", "motion_duration": "1s; color: red"},
    )

    assert 'style="--mcms-motion-name: fade-in;"' in html
    assert "color: red" not in html
    assert _codes(events) == [EventCode.RENDER_MOTION_IGNORED]


def test_motion_properties_join_the_inline_style(
    design_context: DesignContext,
) -> None:
    html, _events = _render(
        design_context,
        {"motion": "fade-in"},
        Style(properties={"margin-top": "var(--space-xl)"}),
    )

    assert 'style="margin-top: var(--space-xl); --mcms-motion-name: fade-in;"' in html


def test_effects_become_classes(design_context: DesignContext) -> None:
    html, events = _render(design_context, style=Style(effects=("lift", "glow")))

    assert 'class="paragraph effect-lift effect-glow"' in html
    assert not list(events.events)


def test_an_effect_the_theme_lacks_is_left_out_with_a_warning(
    design_context: DesignContext,
) -> None:
    html, events = _render(design_context, style=Style(effects=("lift", "sparkle")))

    assert 'class="paragraph effect-lift"' in html
    assert _codes(events) == [EventCode.RENDER_MOTION_IGNORED]


def test_without_a_theme_nothing_is_added() -> None:
    html, events = _render(None, {"motion": "fade-in"}, Style(effects=("lift",)))

    assert 'class="paragraph"' in html
    assert not list(events.events)
