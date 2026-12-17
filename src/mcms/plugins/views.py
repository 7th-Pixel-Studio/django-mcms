"""Serving plugin scripts and styles."""

from __future__ import annotations

from typing import Any, Final

from django.apps import apps
from django.http import FileResponse, Http404, HttpRequest
from django.views.decorators.http import require_safe

#: Content types of the assets plugins may serve.
CONTENT_TYPES: Final[dict[str, str]] = {
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
}


@require_safe
def plugin_asset(
    request: HttpRequest, identifier: str, version: str, path: str
) -> FileResponse:
    """
    Serve a script or style of a plugin that is on.

    Only files the plugin declares are served (editor files only when its
    editor assets are allowed). The URL holds the version and a checksum, so
    responses may be cached for a year.
    """
    manager: Any = apps.get_app_config("mcms_plugins")
    file = manager.plugin_manager.find_asset(identifier, version, path)
    if file is None:
        raise Http404("No such plugin asset.")
    content_type = CONTENT_TYPES.get(file.suffix.lower())
    if content_type is None:
        raise Http404("No such plugin asset.")
    response = FileResponse(file.open("rb"), content_type=content_type)
    response["Cache-Control"] = "public, max-age=31536000, immutable"
    response["X-Content-Type-Options"] = "nosniff"
    return response
