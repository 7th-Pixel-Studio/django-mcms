"""
Every editor endpoint answers with the same JSON envelope (M2).

* Refusals: 401 (not logged in), 403 (not an editor), 405 (not POST).
* Bad bodies: 400 ``editor.request_invalid``.
* Expected failures (``EndpointError``): their status and code.
* Anything else: 500 ``editor.internal_error`` with an error id, logged, and
  without exception text for ordinary editors.
* Success: ``ok: true`` plus the state and the request's events.

These tests use a stand-in endpoint and need no database. The real endpoints
are exercised in ``test_editor_tree_endpoint.py``.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Mapping
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory

from mcms.core.event_codes import EventCode
from mcms.core.events import Severity
from mcms.editor import endpoints
from mcms.editor.endpoints import EditorRequest, EndpointError, editor_endpoint

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


@editor_endpoint("test")
def _echo(request: HttpRequest, call: EditorRequest, mode: str) -> Mapping[str, Any]:
    """Behave according to ``mode``: succeed, fail as expected, or crash."""
    if mode == "expected":
        raise EndpointError(404, EventCode.EDITOR_NOT_FOUND, "No such page.")
    if mode == "crash":
        raise RuntimeError("secret database detail")
    call.events.emit(
        severity=Severity.WARNING,
        code=EventCode.RENDER_STYLE_FAILED,
        message="A warning along the way.",
        operation="test",
        traceback="Traceback: detail",
    )
    return {"echo": call.data}


def _user(*, authenticated: bool = True, superuser: bool = False) -> Any:
    return SimpleNamespace(is_authenticated=authenticated, is_superuser=superuser)


@pytest.fixture(autouse=True)
def _everyone_is_an_editor(
    monkeypatch: pytest.MonkeyPatch, settings: SettingsWrapper
) -> None:
    monkeypatch.setattr(endpoints, "is_editor", lambda user: True)
    settings.DEBUG = False


def _call(
    mode: str = "ok",
    *,
    body: str = '{"value": 1}',
    method: str = "post",
    user: Any = None,
) -> tuple[HttpResponse, dict[str, Any]]:
    factory = RequestFactory()
    if method == "post":
        request = factory.post("/x/", data=body, content_type="application/json")
    else:
        request = factory.get("/x/")
    request.user = user if user is not None else _user()
    response = _echo(request, mode=mode)
    return response, json.loads(response.content)


def test_success_envelope() -> None:
    response, data = _call()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["echo"] == {"value": 1}
    assert [event["code"] for event in data["events"]] == ["render.style_failed"]
    assert "error" not in data


def test_anonymous_users_get_401() -> None:
    response, data = _call(user=_user(authenticated=False))

    assert response.status_code == 401
    assert data["ok"] is False
    assert data["code"] == "editor.forbidden"


def test_non_editors_get_403(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(endpoints, "is_editor", lambda user: False)

    response, data = _call()

    assert response.status_code == 403
    assert data["error"]


def test_get_is_refused_with_405() -> None:
    response, data = _call(method="get")

    assert response.status_code == 405
    assert response["Allow"] == "POST"
    assert data["code"] == "editor.request_invalid"


@pytest.mark.parametrize("body", ["not json", "[1, 2]", '"text"', "\xff"])
def test_bodies_that_are_not_json_objects_get_400(body: str) -> None:
    response, data = _call(body=body)

    assert response.status_code == 400
    assert data["code"] == "editor.request_invalid"


def test_an_empty_body_is_an_empty_object() -> None:
    _response, data = _call(body="")

    assert data["echo"] == {}


def test_expected_failures_use_their_status_and_code() -> None:
    response, data = _call("expected")

    assert response.status_code == 404
    assert data["ok"] is False
    assert data["code"] == "editor.not_found"
    assert data["error"] == "No such page."
    assert data["error_id"] == data["events"][-1]["id"]


def test_unexpected_failures_get_500_with_an_error_id(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.ERROR, logger="mcms.events"):
        response, data = _call("crash")

    assert response.status_code == 500
    assert data["code"] == "editor.internal_error"
    assert data["error_id"] in caplog.text
    assert "secret database detail" in caplog.text  # the log has the detail


def test_ordinary_editors_do_not_see_exception_details() -> None:
    _response, data = _call("crash")

    assert "secret database detail" not in json.dumps(data)
    assert all(event["traceback"] is None for event in data["events"])


def test_superusers_see_tracebacks() -> None:
    _response, data = _call("crash", user=_user(superuser=True))

    (event,) = data["events"]
    assert "secret database detail" in event["traceback"]
    assert event["details"] == "secret database detail"


def test_debug_shows_tracebacks(settings: SettingsWrapper) -> None:
    settings.DEBUG = True

    _response, data = _call()

    assert data["events"][0]["traceback"] == "Traceback: detail"
