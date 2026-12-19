"""
Data contexts being set up, required data, and the editor's example record.

- C58: a data context saved before its source was chosen made the renderer
  look up a source named ``''`` (an error in the log on every keystroke).
  A context without a source (or a name) now loads nothing.
- C59: a *required* context whose query failed (a bad lookup, a value that
  does not suit its field) only logged a warning, and the page answered 200
  without its data. It is now a 404 too.
- C60: on the editor canvas a page such as ``/dest/<title>/`` has no URL
  parameters, so its lookup found nothing and the canvas was empty. The
  canvas now shows the source's first record.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.result import DataContextResult
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import (
    DataExpressionError,
    DataNotFoundError,
    DataQueryError,
)
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

LOOKUP = {
    "lookup": {"field": "title", "value": "--url.title--"},
    "required": True,
}


def _tree(source: str, query: dict[str, Any], name: str = "d") -> RenderTree:
    container = RenderNode("container")
    container.data_context = DataContext(
        type=DataContextType.INTERNAL, source=source, context=name, query=query
    )
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, container)
    tree.add_child(container.id, RenderNode("paragraph", {"content": "--d.title--"}))
    return tree


def _renderer(executor: Mock) -> Renderer:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    return Renderer(registry, executor)


def _record(title: str) -> DataContextResult:
    return DataContextResult.single(RuntimeDataContext().child("d", {"title": title}))


def test_a_context_without_a_source_loads_nothing() -> None:
    executor = Mock()
    events = MCMSEventCollector()

    html = _renderer(executor).render(
        _tree("  ", {}), None, event_collector=events, mode=RenderMode.EDITOR
    )

    executor.execute.assert_not_called()
    assert "<p" in html
    assert EventCode.RENDER_DATA_CONTEXT_FAILED not in [
        event.code for event in events.events
    ]


def test_a_context_without_a_name_loads_nothing() -> None:
    executor = Mock()

    _renderer(executor).render(
        _tree("posts", {}, name=" "), None, mode=RenderMode.EDITOR
    )

    executor.execute.assert_not_called()


@pytest.mark.parametrize(
    "error", [DataQueryError("bad value"), DataExpressionError("--url.x-- missing")]
)
def test_a_required_context_that_fails_is_a_404_for_visitors(error: Exception) -> None:
    executor = Mock()
    executor.execute.side_effect = error
    events = MCMSEventCollector()

    with pytest.raises(DataNotFoundError):
        _renderer(executor).render(
            _tree("destinations", LOOKUP),
            None,
            event_collector=events,
            mode=RenderMode.PUBLIC,
        )
    assert [event.code for event in events.events] == [
        EventCode.RENDER_DATA_CONTEXT_FAILED
    ]


def test_an_optional_context_that_fails_still_renders_the_page() -> None:
    executor = Mock()
    executor.execute.side_effect = DataQueryError("bad value")

    html = _renderer(executor).render(
        _tree("destinations", {"limit": 2}), None, mode=RenderMode.PUBLIC
    )

    assert "<div" in html


def test_the_canvas_shows_the_first_record_when_the_lookup_finds_nothing() -> None:
    executor = Mock()
    executor.execute.side_effect = [DataNotFoundError("none"), _record("Amboseli")]
    events = MCMSEventCollector()

    html = _renderer(executor).render(
        _tree("destinations", LOOKUP),
        None,
        event_collector=events,
        mode=RenderMode.EDITOR,
    )

    assert "Amboseli" in html
    preview_query = executor.execute.call_args_list[1].args[0].query
    assert preview_query == {"limit": 1}
    assert list(events.events) == []


def test_the_canvas_is_quiet_when_the_url_parameter_has_no_value() -> None:
    executor = Mock()
    executor.execute.side_effect = [
        DataExpressionError("'title' is not in 'url'"),
        _record("Serengeti"),
    ]
    events = MCMSEventCollector()

    html = _renderer(executor).render(
        _tree("destinations", LOOKUP),
        None,
        event_collector=events,
        mode=RenderMode.EDITOR,
    )

    assert "Serengeti" in html
    assert list(events.events) == []


def test_the_canvas_reports_a_real_query_error_and_still_shows_an_example() -> None:
    executor = Mock()
    executor.execute.side_effect = [
        DataQueryError("'slug' cannot be used for a lookup"),
        _record("Masai Mara"),
    ]
    events = MCMSEventCollector()

    html = _renderer(executor).render(
        _tree("destinations", LOOKUP),
        None,
        event_collector=events,
        mode=RenderMode.EDITOR,
    )

    assert "Masai Mara" in html
    assert [event.code for event in events.events] == [
        EventCode.RENDER_DATA_CONTEXT_FAILED
    ]


def test_visitors_never_see_an_example_record() -> None:
    executor = Mock()
    executor.execute.side_effect = [DataNotFoundError("none"), _record("Amboseli")]

    with pytest.raises(DataNotFoundError):
        _renderer(executor).render(
            _tree("destinations", LOOKUP), None, mode=RenderMode.PUBLIC
        )
    assert executor.execute.call_count == 1


def test_query_keys_mcms_does_not_use_are_reported_on_the_canvas_only() -> None:
    executor = Mock()
    executor.execute.return_value = _record("Amboseli")
    editor_events = MCMSEventCollector()
    public_events = MCMSEventCollector()
    tree = _tree("posts", {"note": "mine"})

    html = _renderer(executor).render(
        tree, None, event_collector=editor_events, mode=RenderMode.EDITOR
    )
    _renderer(executor).render(
        tree, None, event_collector=public_events, mode=RenderMode.PUBLIC
    )

    assert "Amboseli" in html
    assert EventCode.RENDER_QUERY_KEYS_IGNORED in [e.code for e in editor_events.events]
    assert not public_events.events
