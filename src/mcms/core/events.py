"""
Structured events for MCMS operations.

An event describes one thing that happened while rendering or editing: what
(``code``), how bad (``severity``), where (``node_id``, ``component_id``,
``field``), and a unique ``id``. The id is written to the server log with the
event, so an error shown in the editor can be found in the logs. Events do not
replace Python's logging; :class:`mcms.core.event_collector.MCMSEventCollector`
logs them as well as collecting them.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from dataclasses import field as dataclass_field
from datetime import UTC, datetime
from enum import StrEnum
from traceback import format_exception
from typing import Any
from uuid import uuid4


class Severity(StrEnum):
    """Severity levels of MCMS events."""

    DEBUG = "debug"
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    FATAL = "fatal"


@dataclass(frozen=True, slots=True)
class MCMSEvent:
    """
    A structured diagnostic event produced by an MCMS operation.

    Attributes
    ----------
    severity:
        How serious the event is.
    code:
        A stable code from :class:`mcms.core.event_codes.EventCode` (or a
        plugin's own ``area.problem`` code).
    message:
        A sentence an editor can understand.
    operation:
        What was being done, e.g. ``"render"`` or ``"tree.update_node"``.
    id:
        Unique id; also written to the server log ("error id").
    timestamp:
        When the event happened (UTC).
    details:
        Extra text for developers, e.g. the data that was sent.
    traceback:
        The Python traceback, if any. Only sent to users allowed to see it.
    node_id, component_id, field:
        Where in the tree the problem is, when it concerns one node.
    """

    severity: Severity
    code: str
    message: str
    operation: str

    id: str = dataclass_field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = dataclass_field(default_factory=lambda: datetime.now(UTC))
    details: str | None = None
    traceback: str | None = None
    node_id: str | None = None
    component_id: str | None = None
    field: str | None = None

    def to_dict(self, *, include_traceback: bool = False) -> dict[str, Any]:
        """
        Return a JSON-compatible representation.

        Tracebacks are left out unless ``include_traceback`` is true, so raw
        exception details are never sent to the browser by default.
        """
        event = asdict(self)
        event["severity"] = self.severity.value
        event["code"] = str(self.code)
        event["timestamp"] = self.timestamp.isoformat()
        if not include_traceback:
            event["traceback"] = None
        return event


def format_exception_traceback(exception: BaseException) -> str:
    """Format an exception using Python's standard traceback format."""
    return "".join(
        format_exception(type(exception), exception, exception.__traceback__)
    )
