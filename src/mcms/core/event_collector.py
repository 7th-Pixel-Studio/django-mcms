"""
Collecting the events of one operation, and logging them.

Create one collector per request or operation and pass it down; never share
one between requests, or users would see each other's events.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from mcms.core.events import MCMSEvent, Severity

EventCallback = Callable[[MCMSEvent], None]

logger = logging.getLogger("mcms.events")

#: Python log level for each event severity.
_LOG_LEVELS: dict[Severity, int] = {
    Severity.DEBUG: logging.DEBUG,
    Severity.INFO: logging.INFO,
    Severity.SUCCESS: logging.INFO,
    Severity.WARNING: logging.WARNING,
    Severity.ERROR: logging.ERROR,
    Severity.FATAL: logging.CRITICAL,
}


class MCMSEventCollector:
    """Collect events, log them, and notify subscribers."""

    def __init__(self) -> None:
        self._events: list[MCMSEvent] = []
        self._callbacks: list[EventCallback] = []

    def count(self) -> int:
        """Return how many events have been recorded."""
        return len(self._events)

    def has_errors(self) -> bool:
        """Return whether any recorded event is an error or worse."""
        return any(
            event.severity in (Severity.ERROR, Severity.FATAL) for event in self._events
        )

    def subscribe(self, callback: EventCallback) -> None:
        """Subscribe a callback to newly recorded events."""
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unsubscribe(self, callback: EventCallback) -> None:
        """Remove a previously registered callback."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def clear(self) -> None:
        """Clear the collected events and the subscriber list."""
        self._events.clear()
        self._callbacks.clear()

    def emit(
        self,
        *,
        severity: Severity,
        code: str,
        message: str,
        operation: str,
        details: str | None = None,
        traceback: str | None = None,
        node_id: str | None = None,
        component_id: str | None = None,
        field: str | None = None,
    ) -> MCMSEvent:
        """
        Record an event, log it, and notify subscribers.

        Warnings and worse are logged with the event's id, its code and,
        when given, the node and component, plus the traceback.
        """
        event = MCMSEvent(
            severity=severity,
            code=code,
            message=message,
            operation=operation,
            details=details,
            traceback=traceback,
            node_id=node_id,
            component_id=component_id,
            field=field,
        )
        self._events.append(event)
        self._log(event)

        for callback in tuple(self._callbacks):
            try:
                callback(event)
            except Exception:
                # A broken subscriber must not interrupt the operation.
                logger.exception("An MCMS event subscriber failed.")

        return event

    @staticmethod
    def _log(event: MCMSEvent) -> None:
        """Write the event to the ``mcms.events`` logger."""
        level = _LOG_LEVELS[event.severity]
        if level < logging.WARNING:
            return
        where = ""
        if event.node_id or event.component_id:
            where = f" node={event.node_id} component={event.component_id}"
        logger.log(
            level,
            "[%s] %s %s: %s%s%s",
            event.id,
            event.code,
            event.operation,
            event.message,
            where,
            f"\n{event.traceback}" if event.traceback else "",
        )

    @property
    def events(self) -> tuple[MCMSEvent, ...]:
        """Return an immutable snapshot of collected events."""
        return tuple(self._events)

    def serialize(self, *, include_traceback: bool = False) -> list[dict[str, Any]]:
        """Serialize the collected events for a JSON response."""
        return [
            event.to_dict(include_traceback=include_traceback) for event in self._events
        ]
