"""
Structured events for MCMS editor operations.

Events provide a consistent interface for reporting operation outcomes
to editor interfaces without replacing Python's logging system.
"""

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from traceback import format_exception
from typing import Any
from uuid import uuid4


class Severity(StrEnum):
    """Severity levels supported by MCMS editor events."""

    DEBUG = "debug"
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    FATAL = "fatal"


@dataclass(frozen=True, slots=True)
class MCMSEvent:
    """A structured diagnostic event produced by an MCMS operation."""

    severity: Severity
    code: str
    message: str
    operation: str

    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(UTC),
    )
    details: str | None = None
    traceback: str | None = None

    def to_dict(
        self,
        *,
        include_traceback: bool = False,
    ) -> dict[str, Any]:
        """
        Return a JSON-compatible event representation.

        Tracebacks are excluded unless explicitly authorized by the
        caller. The frontend should never receive raw exception details
        by default.
        """
        event = asdict(self)

        event["severity"] = self.severity.value
        event["timestamp"] = self.timestamp.isoformat()

        if not include_traceback:
            event["traceback"] = None

        return event


def format_exception_traceback(
    exception: BaseException,
) -> str:
    """Format an exception using Python's standard traceback format."""
    return "".join(
        format_exception(
            type(exception),
            exception,
            exception.__traceback__,
        )
    )
