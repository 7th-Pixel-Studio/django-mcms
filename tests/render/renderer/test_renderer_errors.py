"""
The renderer keeps going when part of a page fails (M2).

* A node that fails is left out with its children; its siblings still render.
* What replaces it depends on the mode: nothing (public), an HTML comment with
  the error id (public with DEBUG), a placeholder (editor), or the exception
  (strict).
* Smaller failures (style, attribute, content, data context) degrade only that
  part of the node.
* Every failure is an event naming the node and component.
* A structurally broken tree still raises: no page can be built from it.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.string.text import TextField
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.data.contexts.base import DataContext, DataContextType
from mcms.design.styles.style import Style
from mcms.render import renderer as renderer_module
from mcms.render.exceptions import (
    InvalidComponentReferenceError,
    RenderNodeValidationError,
    RenderTreeValidationError,
)
from mcms.render.node import RenderNode
from mcms.render.renderer import ERROR_PLACEHOLDER_CLASS, Renderer, RenderMode
from mcms.render.tree import RenderTree

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")
BAD_ID = UUID("00000000-0000-0000-0000-000000000002")
GOOD_ID = UUID("00000000-0000-0000-0000-000000000003")
GRANDCHILD_ID = UUID("00000000-0000-0000-0000-000000000004")


class _Registry(ComponentRegistry):
    """A component registry pre-filled with the given components."""

    def __init__(self, *components: Component) -> None:
        super().__init__()
        for component in components:
            self.register(component.metadata.identifier, component)


def _metadata(identifier: str) -> ComponentMetadata:
    return ComponentMetadata(
        identifier=identifier,
        label=identifier.title(),
        description=f"{identifier} component.",
        category="content",
    )


def _text() -> Component:
    return Component(
        metadata=_metadata("text"),
        html_tag="p",
        fields={"content": TextField(name="content")},
        content_field="content",
    )


def _container() -> Component:
    return Component(metadata=_metadata("container"), html_tag="div")


def _renderer(executor: Any = None) -> Renderer:
    return Renderer(_Registry(_text(), _container()), executor or Mock())


def _tree(bad: RenderNode) -> RenderTree:
    """container > [bad, text "Still here"]."""
    tree = RenderTree(root=RenderNode("container", id=ROOT_ID))
    tree.add_child(ROOT_ID, bad)
    tree.add_child(ROOT_ID, RenderNode("text", {"content": "Still here"}, id=GOOD_ID))
    return tree


@pytest.fixture(autouse=True)
def _no_debug(monkeypatch: pytest.MonkeyPatch) -> None:
    """Public output must not depend on the settings the tests run with."""
    monkeypatch.setattr(renderer_module, "_debug_enabled", lambda: False)


P_OPEN = f'<p id="{ROOT_ID}" class="text">'


def _unknown() -> RenderNode:
    return RenderNode("not-installed", id=BAD_ID)


def _codes(events: MCMSEventCollector) -> list[str]:
    return [event.code for event in events.events]


# --- Failed nodes ---------------------------------------------------------------


def test_public_mode_leaves_a_failed_node_out_and_keeps_its_siblings() -> None:
    events = MCMSEventCollector()

    html = _renderer().render(_tree(_unknown()), event_collector=events)

    assert "Still here" in html
    assert "not-installed" not in html
    assert ERROR_PLACEHOLDER_CLASS not in html


def test_public_mode_is_the_default() -> None:
    html = _renderer().render(_tree(_unknown()))

    assert "Still here" in html


def test_unknown_component_is_reported_with_node_and_component() -> None:
    events = MCMSEventCollector()

    _renderer().render(_tree(_unknown()), event_collector=events)

    (event,) = events.events
    assert event.code == EventCode.RENDER_COMPONENT_UNKNOWN
    assert event.node_id == str(BAD_ID)
    assert event.component_id == "not-installed"
    assert event.traceback


def test_children_of_a_failed_node_are_left_out_with_it() -> None:
    tree = _tree(_unknown())
    tree.add_child(
        BAD_ID, RenderNode("text", {"content": "Grandchild"}, id=GRANDCHILD_ID)
    )

    html = _renderer().render(tree)

    assert "Grandchild" not in html
    assert "Still here" in html


def test_invalid_values_are_reported_as_an_invalid_node() -> None:
    events = MCMSEventCollector()
    bad = RenderNode("text", {"content": "x", "no_such_field": 1}, id=BAD_ID)

    html = _renderer().render(_tree(bad), event_collector=events)

    assert _codes(events) == [EventCode.RENDER_NODE_INVALID]
    assert "Still here" in html


def test_a_node_that_raises_while_rendering_is_reported_as_failed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events = MCMSEventCollector()
    renderer = _renderer()
    real = Renderer._render_content

    def explode(
        self: Renderer,
        component: Component,
        node: RenderNode,
        *args: Any,
        **kwargs: Any,
    ) -> str:
        if node.id == BAD_ID:
            raise RuntimeError("boom")
        return real(self, component, node, *args, **kwargs)

    monkeypatch.setattr(Renderer, "_render_content", explode)

    html = renderer.render(
        _tree(RenderNode("text", {"content": "x"}, id=BAD_ID)), event_collector=events
    )

    assert _codes(events) == [EventCode.RENDER_NODE_FAILED]
    assert "boom" in events.events[0].message
    assert "Still here" in html


def test_editor_mode_shows_a_placeholder_for_the_failed_node() -> None:
    events = MCMSEventCollector()

    html = _renderer().render(
        _tree(_unknown()), event_collector=events, mode=RenderMode.EDITOR
    )

    (event,) = events.events
    assert f'class="{ERROR_PLACEHOLDER_CLASS}"' in html
    assert f'id="{BAD_ID}"' in html  # so the editor can select it
    assert f'data-node-id="{BAD_ID}"' in html
    assert f'data-error-id="{event.id}"' in html
    assert "Still here" in html


def test_editor_placeholder_escapes_the_message() -> None:
    bad = RenderNode("<script>alert(1)</script>", id=BAD_ID)

    html = _renderer().render(_tree(bad), mode=RenderMode.EDITOR)

    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_public_mode_with_debug_marks_the_failed_node_with_a_comment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(renderer_module, "_debug_enabled", lambda: True)
    events = MCMSEventCollector()

    html = _renderer().render(_tree(_unknown()), event_collector=events)

    assert f"error id {events.events[0].id}" in html
    assert html.count("<!--") == 1


def test_strict_mode_raises_the_original_problem() -> None:
    with pytest.raises(InvalidComponentReferenceError):
        _renderer().render(_tree(_unknown()), mode=RenderMode.STRICT)

    bad = RenderNode("text", {"no_such_field": 1}, id=BAD_ID)
    with pytest.raises(RenderNodeValidationError):
        _renderer().render(_tree(bad), mode=RenderMode.STRICT)


def test_a_failed_root_gives_an_empty_page_in_public_mode() -> None:
    tree = RenderTree(root=RenderNode("not-installed", id=ROOT_ID))

    assert _renderer().render(tree) == ""


def test_a_broken_tree_structure_still_raises() -> None:
    tree = _tree(_unknown())
    tree.children_mapping[ROOT_ID].append(UUID(int=99))  # type: ignore[index]

    with pytest.raises(RenderTreeValidationError):
        _renderer().render(tree)


# --- Partial failures -------------------------------------------------------------


def test_a_style_that_cannot_compile_is_dropped_and_reported() -> None:
    events = MCMSEventCollector()
    design_context = Mock()
    design_context.compile_style.side_effect = ValueError("unknown token")
    tree = RenderTree(
        root=RenderNode(
            "text",
            {"content": "Hi"},
            style=Style(properties={"color": "x"}),
            id=ROOT_ID,
        )
    )

    html = _renderer().render(tree, design_context, event_collector=events)

    assert html == f"{P_OPEN}Hi</p>"
    assert _codes(events) == [EventCode.RENDER_STYLE_FAILED]
    assert events.events[0].node_id == str(ROOT_ID)


def test_content_that_cannot_be_resolved_is_left_empty_and_reported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events = MCMSEventCollector()
    renderer = _renderer()
    monkeypatch.setattr(
        renderer.data_value_resolver,
        "resolve_text",
        Mock(side_effect=LookupError("no post")),
    )
    tree = RenderTree(
        root=RenderNode("text", {"content": "--post.title--"}, id=ROOT_ID)
    )

    html = renderer.render(tree, event_collector=events)

    assert html == f"{P_OPEN}</p>"
    assert _codes(events) == [EventCode.RENDER_CONTENT_UNRESOLVED]
    assert events.events[0].field == "content"


def test_a_failing_data_context_falls_back_and_is_reported() -> None:
    events = MCMSEventCollector()
    executor = Mock()
    executor.execute.side_effect = RuntimeError("database down")
    node = RenderNode(
        "text",
        {"content": "Hi"},
        data_context=DataContext(
            type=DataContextType.INTERNAL, source="post", context="post", query={}
        ),
        id=ROOT_ID,
    )

    html = _renderer(executor).render(RenderTree(root=node), event_collector=events)

    assert html == f"{P_OPEN}Hi</p>"
    assert _codes(events) == [EventCode.RENDER_DATA_CONTEXT_FAILED]


def test_without_a_collector_failures_are_still_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level("ERROR", logger="mcms.events"):
        _renderer().render(_tree(_unknown()))

    assert "render.component_unknown" in caplog.text


def test_render_state_does_not_leak_between_calls() -> None:
    renderer = _renderer()
    renderer.render(_tree(_unknown()), mode=RenderMode.EDITOR)

    # A direct render_node call (outside render()) keeps the strict default.
    with pytest.raises(InvalidComponentReferenceError):
        renderer.render_node(_unknown(), _tree(_unknown()))


def test_a_missing_required_record_is_not_contained() -> None:
    """``"required": true`` must reach the runtime, which answers 404 (M3b)."""
    from mcms.data.exceptions import DataNotFoundError

    executor = Mock()
    executor.execute.side_effect = DataNotFoundError("no post")
    node = RenderNode(
        "text",
        {"content": "Hi"},
        data_context=DataContext(
            type=DataContextType.INTERNAL,
            source="post",
            context="post",
            query={"required": True},
        ),
        id=ROOT_ID,
    )

    with pytest.raises(DataNotFoundError):
        _renderer(executor).render(RenderTree(root=node))
