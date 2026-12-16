"""
Events and the event collector (M2).

* Events carry where a problem is (node, component, field) and an error id.
* Tracebacks leave the server only when asked for.
* The collector logs warnings and errors with the error id, so a problem shown
  in the editor can be found in the log.
* A broken subscriber does not interrupt the operation.
"""

from __future__ import annotations

import logging

import pytest

from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import MCMSEvent, Severity, format_exception_traceback


def _emit(
    collector: MCMSEventCollector, severity: Severity = Severity.ERROR
) -> MCMSEvent:
    return collector.emit(
        severity=severity,
        code=EventCode.RENDER_NODE_FAILED,
        message="Broken.",
        operation="render",
        traceback="Traceback: secret",
        node_id="node-1",
        component_id="paragraph",
        field="content",
    )


def test_event_codes_are_area_dot_problem() -> None:
    for code in EventCode:
        area, _, problem = code.value.partition(".")
        assert area in {"render", "editor", "form"}
        assert problem


def test_event_codes_are_unique() -> None:
    values = [code.value for code in EventCode]
    assert len(values) == len(set(values))


def test_event_records_where_the_problem_is() -> None:
    event = _emit(MCMSEventCollector())

    data = event.to_dict()

    assert data["node_id"] == "node-1"
    assert data["component_id"] == "paragraph"
    assert data["field"] == "content"
    assert data["code"] == "render.node_failed"
    assert data["severity"] == "error"
    assert data["id"]


def test_to_dict_leaves_the_traceback_out_by_default() -> None:
    event = _emit(MCMSEventCollector())

    assert event.to_dict()["traceback"] is None
    assert event.to_dict(include_traceback=True)["traceback"] == "Traceback: secret"


def test_each_event_gets_its_own_id() -> None:
    collector = MCMSEventCollector()

    assert _emit(collector).id != _emit(collector).id


def test_collector_logs_errors_with_the_error_id(
    caplog: pytest.LogCaptureFixture,
) -> None:
    collector = MCMSEventCollector()

    with caplog.at_level(logging.WARNING, logger="mcms.events"):
        event = _emit(collector)

    assert event.id in caplog.text
    assert "render.node_failed" in caplog.text
    assert "node=node-1" in caplog.text


def test_collector_does_not_log_successes(caplog: pytest.LogCaptureFixture) -> None:
    collector = MCMSEventCollector()

    with caplog.at_level(logging.DEBUG, logger="mcms.events"):
        _emit(collector, Severity.SUCCESS)

    assert caplog.text == ""


def test_has_errors() -> None:
    collector = MCMSEventCollector()
    _emit(collector, Severity.WARNING)
    assert not collector.has_errors()

    _emit(collector, Severity.ERROR)
    assert collector.has_errors()


def test_a_failing_subscriber_does_not_stop_the_emit() -> None:
    collector = MCMSEventCollector()
    received: list[MCMSEvent] = []

    def broken(event: MCMSEvent) -> None:
        raise RuntimeError("subscriber bug")

    collector.subscribe(broken)
    collector.subscribe(received.append)

    event = _emit(collector)

    assert received == [event]
    assert collector.count() == 1


def test_serialize_respects_include_traceback() -> None:
    collector = MCMSEventCollector()
    _emit(collector)

    assert collector.serialize()[0]["traceback"] is None
    assert collector.serialize(include_traceback=True)[0]["traceback"]


def test_format_exception_traceback_names_the_exception() -> None:
    try:
        raise ValueError("bad value")
    except ValueError as error:
        text = format_exception_traceback(error)

    assert "ValueError: bad value" in text
