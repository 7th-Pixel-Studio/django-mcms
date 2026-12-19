"""
The contract shared by every editor endpoint (the URLs the editor's JavaScript
calls).

Wrap an endpoint in :func:`editor_endpoint` and it will:

* refuse anonymous users (401), users who are not editors (403) and anything
  but POST (405);
* parse the body, which must be a JSON object (400 ``editor.request_invalid``);
* give the endpoint its own :class:`~mcms.core.event_collector.MCMSEventCollector`;
* turn an :class:`EndpointError` into its status and code, and any other
  exception into a 500 ``editor.internal_error`` that is logged with an error
  id. The endpoint never answers with an HTML error page.

Every response is a JSON object, the *envelope*::

    {"ok": true,  "events": [...], ...state}                 # success
    {"ok": false, "error": "…", "code": "editor.…",
     "error_id": "…", "events": [...]}                      # failure

Tracebacks are included in events only for superusers or when ``DEBUG`` is on.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse

from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import MCMSEvent, Severity, format_exception_traceback
from mcms.core.permissions import is_editor


class EndpointError(Exception):
    """
    An expected failure of an editor request, answered with ``status``.

    Raise it from an endpoint (or anything it calls) to answer with a clear
    message instead of a 500. Nothing is saved when it is raised before the
    save step.
    """

    def __init__(
        self,
        status: int,
        code: EventCode,
        message: str,
        *,
        details: str | None = None,
        node_id: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details
        self.node_id = node_id


@dataclass(frozen=True, slots=True)
class EditorRequest:
    """What an editor endpoint receives besides the Django request."""

    #: The parsed JSON body.
    data: Mapping[str, Any]
    #: Collects this request's events; returned to the editor in the envelope.
    events: MCMSEventCollector


#: The function an endpoint implements: returns the state to send back.
EndpointFunction = Callable[..., Mapping[str, Any]]


def may_see_tracebacks(request: HttpRequest) -> bool:
    """Return whether tracebacks may be sent to this request's user."""
    user = getattr(request, "user", None)
    return bool(settings.DEBUG or (user is not None and user.is_superuser))


def envelope(
    request: HttpRequest,
    events: MCMSEventCollector,
    *,
    status: int = 200,
    state: Mapping[str, Any] | None = None,
    error: str | None = None,
    code: str | None = None,
    error_id: str | None = None,
) -> JsonResponse:
    """Build the JSON envelope described in this module's docstring."""
    body: dict[str, Any] = {"ok": error is None}
    if state:
        body.update(state)
    if error is not None:
        body["error"] = error
        body["code"] = code
        body["error_id"] = error_id
    body["events"] = events.serialize(include_traceback=may_see_tracebacks(request))
    return JsonResponse(body, status=status)


def _failure(
    request: HttpRequest,
    events: MCMSEventCollector,
    *,
    status: int,
    code: EventCode,
    message: str,
    operation: str,
    details: str | None = None,
    error: BaseException | None = None,
    node_id: str | None = None,
) -> JsonResponse:
    """Record a failure event and answer with it."""
    event: MCMSEvent = events.emit(
        severity=Severity.ERROR,
        code=code,
        message=message,
        operation=operation,
        details=details,
        traceback=format_exception_traceback(error) if error is not None else None,
        node_id=node_id,
    )
    return envelope(
        request,
        events,
        status=status,
        error=message,
        code=str(code),
        error_id=event.id,
    )


def parse_body(request: HttpRequest) -> dict[str, Any]:
    """
    Return the request body as a dict.

    Raises
    ------
    EndpointError
        400 if the body is not UTF-8 JSON or not a JSON object.
    """
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EndpointError(
            400,
            EventCode.EDITOR_REQUEST_INVALID,
            f"The request is not valid JSON: {error}",
        ) from error
    if not isinstance(data, dict):
        raise EndpointError(
            400, EventCode.EDITOR_REQUEST_INVALID, "The request must be a JSON object."
        )
    return data


def editor_endpoint(
    operation: str,
) -> Callable[[EndpointFunction], Callable[..., HttpResponse]]:
    """
    Turn ``function(request, editor_request, **kwargs) -> state`` into a view.

    Parameters
    ----------
    operation:
        Name used in events and logs, e.g. ``"page.tree"``. The endpoint may
        refine it with the operation it performs.
    """

    def decorate(function: EndpointFunction) -> Callable[..., HttpResponse]:
        @functools.wraps(function)
        def view(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
            events = MCMSEventCollector()

            user = getattr(request, "user", None)
            if user is None or not user.is_authenticated:
                return _failure(
                    request,
                    events,
                    status=401,
                    code=EventCode.EDITOR_FORBIDDEN,
                    message="You must be logged in.",
                    operation=operation,
                )
            if not is_editor(user):
                return _failure(
                    request,
                    events,
                    status=403,
                    code=EventCode.EDITOR_FORBIDDEN,
                    message="You do not have permission to edit MCMS content.",
                    operation=operation,
                )
            if request.method != "POST":
                response = _failure(
                    request,
                    events,
                    status=405,
                    code=EventCode.EDITOR_REQUEST_INVALID,
                    message="Editor operations must be sent with POST.",
                    operation=operation,
                )
                response["Allow"] = "POST"
                return response

            try:
                data = parse_body(request)
                state = function(
                    request, EditorRequest(data=data, events=events), *args, **kwargs
                )
            except EndpointError as error:
                return _failure(
                    request,
                    events,
                    status=error.status,
                    code=error.code,
                    message=error.message,
                    operation=operation,
                    details=error.details,
                    node_id=error.node_id,
                )
            except Exception as error:
                return _failure(
                    request,
                    events,
                    status=500,
                    code=EventCode.EDITOR_INTERNAL_ERROR,
                    message=(
                        "Something went wrong and nothing was saved. "
                        "Quote the error id when reporting this."
                    ),
                    operation=operation,
                    # Exception text can reveal internals: only for users
                    # who may see tracebacks. The log always has it.
                    details=str(error) if may_see_tracebacks(request) else None,
                    error=error,
                )
            return envelope(request, events, state=state)

        # Editor endpoints are called with the CSRF header, so CSRF
        # protection stays on (no csrf_exempt).
        return view

    return decorate
