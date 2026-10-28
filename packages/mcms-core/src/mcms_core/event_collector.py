
"""
Editor event collection and callback dispatch.
"""

from collections.abc import Callable
from typing import Any

import logging

from mcms_core.events import MCMSEvent, Severity


EventCallback = Callable[[MCMSEvent], None]
logger = logging.getLogger(__name__)


class MCMSEventCollector:
    """Collect editor events and notify interested subscribers."""

    def __init__(self) -> None:
        self._events: list[MCMSEvent] = []
        self._callbacks: list[EventCallback] = []

    def count(self) -> int:
        return len(self._events)

    def subscribe(self, callback: EventCallback) -> None:
        """Subscribe a callback to newly recorded events."""
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unsubscribe(self, callback: EventCallback) -> None:
        """Remove a previously registered callback."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def clear(self) -> None:
        """Clear the collected events and reset the subscriber list."""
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
    ) -> MCMSEvent:
        """Record an event and notify subscribers."""
        event = MCMSEvent(
            severity=severity,
            code=code,
            message=message,
            operation=operation,
            details=details,
            traceback=traceback,
        )

        self._events.append(event)

        for callback in tuple(self._callbacks):
            try:
                callback(event)
            except Exception:
                # A broken subscriber must not interrupt the operation.
                # Production code should also log this failure.
                pass

        if severity == Severity.ERROR:
            self.report_editor_error(
                message=message,
                operation=operation,
                traceback=traceback or "No traceback available.",
            )

        return event

    def report_editor_error(
        self,
        message: str,
        operation: str,
        traceback: str,
    ) -> None:
        """
        Log an exception normally and record an editor-facing error event.

        The exception is not re-raised by this helper. Callers should only
        use this behavior when they have deliberately decided the failure
        is recoverable.
        """
        logger.error(
            "%s failed: %s\n%s",
            operation,
            message,
            traceback
        )

    @property
    def events(self) -> tuple[MCMSEvent, ...]:
        """Return an immutable snapshot of collected events."""
        return tuple(self._events)

    def serialize(
        self,
        *,
        include_traceback: bool = False,
    ) -> list[dict[str, Any]]:
        """Serialize the collected events for an editor response."""
        return [
            event.to_dict(include_traceback=include_traceback)
            for event in self._events
        ]
