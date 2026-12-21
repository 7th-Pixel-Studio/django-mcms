"""
Public views: every published page, form submissions, the sitemap and robots.txt.

Include :mod:`mcms.urls` **last** in your project's URLs: its page route
matches every path, so anything listed after it is never reached.
"""

from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape

from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponseRedirect,
    JsonResponse,
)
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST, require_safe

from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import Severity, format_exception_traceback
from mcms.pages import forms
from mcms.pages.enums import PageStatus
from mcms.pages.routing import is_pattern
from mcms.runtime import get_runtime
from mcms.sites.services import current_site, not_found_path_for_site


@require_safe
def page(request: HttpRequest) -> HttpResponse:
    """
    Serve the published page (or redirect) for ``request.path``.

    Otherwise the site's "Page not found" page, with status 404 (see
    :meth:`~mcms.runtime.MCMSRuntime.not_found_response`).
    """
    runtime = get_runtime()
    try:
        return runtime.page_response(request)
    except Http404:
        return runtime.not_found_response(request)


def not_found(request: HttpRequest, exception: Exception | None = None) -> HttpResponse:
    """
    Django's 404 handler showing the site's "Page not found" page.

    MCMS pages already answer with it. To use it for every 404 of the project
    (your own views, a missing form handler), set in your root URLconf::

        handler404 = "mcms.views.not_found"
    """
    return get_runtime().not_found_response(request)


@require_safe
def sitemap(request: HttpRequest) -> HttpResponse:
    """
    Return ``sitemap.xml`` for the request's site.

    Lists published pages, except pages marked "noindex", pages whose path
    has parameters (their URLs depend on data) and pages not everyone may see.
    """
    from mcms.pages.models.pages import PageModel

    site = current_site(request)
    models = (
        PageModel.objects.filter(
            site_id=site.id,
            noindex=False,
            access={},
            versions__status=PageStatus.PUBLISHED.value,
        )
        .distinct()
        .order_by("path")
    )
    not_found_page = not_found_path_for_site(site.id)
    entries: list[str] = []
    for model in models:
        if is_pattern(model.path) or model.path == not_found_page:
            continue
        version = model.versions.filter(status=PageStatus.PUBLISHED.value).first()
        lastmod = ""
        if version is not None and version.published_at is not None:
            lastmod = f"<lastmod>{version.published_at.date().isoformat()}</lastmod>"
        location = xml_escape(request.build_absolute_uri(model.path))
        entries.append(f"<url><loc>{location}</loc>{lastmod}</url>")
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    return HttpResponse(body, content_type="application/xml; charset=utf-8")


@require_safe
def robots(request: HttpRequest) -> HttpResponse:
    """Return ``robots.txt``: allow everything, and point to the sitemap."""
    sitemap_url = request.build_absolute_uri("/sitemap.xml")
    return HttpResponse(
        f"User-agent: *\nAllow: /\n\nSitemap: {sitemap_url}\n",
        content_type="text/plain; charset=utf-8",
    )


@require_POST
def submit_form(request: HttpRequest, handler: str) -> HttpResponse:
    """
    Run form handler ``handler`` on the posted form (see :mod:`mcms.pages.forms`).

    Answers JSON to requests that accept it; otherwise redirects to the form's
    ``next`` field or the page it came from, adding ``form=sent`` or
    ``form=error``. A visitor over the submission limit gets status 429; an
    accepted submission is e-mailed to the site's notification addresses.
    """
    if handler not in forms.form_handlers:
        raise Http404(f"No form handler '{handler}'.")
    site = current_site(request)
    page_path = _referring_path(request)
    status = 200

    if forms.over_rate_limit(request, site.id):
        MCMSEventCollector().emit(
            severity=Severity.WARNING,
            code=EventCode.FORM_RATE_LIMITED,
            message=(
                f"Form submission refused: too many from {forms.client_ip(request)} "
                f"(handler '{handler}')."
            ),
            operation="form.submit",
        )
        status = 429
        result = forms.FormResult(
            ok=False,
            message="Too many submissions. Please wait a few minutes and try again.",
        )
    elif request.POST.get(forms.HONEYPOT_FIELD):
        # A bot filled the hidden field: pretend it worked, keep nothing.
        result = forms.FormResult()
    else:
        data = _clean_fields(request)
        if data is None:
            status = 400
            result = forms.FormResult(ok=False, message="The form is too large.")
        else:
            submission = forms.FormSubmission(
                form=(request.POST.get("form") or handler)[:100],
                data=data,
                site_id=site.id,
                page_path=page_path,
            )
            try:
                result = forms.form_handlers.get(handler)(request, submission)
            except Exception as error:
                event = MCMSEventCollector().emit(
                    severity=Severity.ERROR,
                    code=EventCode.FORM_HANDLER_FAILED,
                    message=f"Form handler '{handler}' failed: {error}",
                    operation="form.submit",
                    traceback=format_exception_traceback(error),
                )
                status = 500
                result = forms.FormResult(
                    ok=False,
                    message=(
                        "Sorry, the form could not be sent. Please try again later "
                        f"(error id {event.id})."
                    ),
                )
            if not result.ok and status == 200:
                status = 422
            if result.ok:
                _notify(submission, site.name or site.domain)

    if "application/json" in request.headers.get("Accept", ""):
        return JsonResponse(
            {"ok": result.ok, "message": result.message, "errors": dict(result.errors)},
            status=status,
        )
    target = _redirect_target(request, page_path)
    separator = "&" if "?" in target else "?"
    return HttpResponseRedirect(
        f"{target}{separator}form={'sent' if result.ok else 'error'}"
    )


def _notify(submission: forms.FormSubmission, site_name: str) -> None:
    """E-mail an accepted submission; a failure is logged, never shown."""
    try:
        forms.notify(submission, site_name)
    except Exception as error:
        MCMSEventCollector().emit(
            severity=Severity.WARNING,
            code=EventCode.FORM_NOTIFICATION_FAILED,
            message=(
                f"The '{submission.form}' submission was kept, but the "
                f"notification e-mail failed: {error}"
            ),
            operation="form.notify",
            traceback=format_exception_traceback(error),
        )


def _clean_fields(request: HttpRequest) -> dict[str, str | list[str]] | None:
    """Return the posted fields for handlers, or ``None`` if over the limits."""
    names = [name for name in request.POST if name not in forms.RESERVED_FIELDS]
    if len(names) > forms.MAX_FIELDS:
        return None
    data: dict[str, str | list[str]] = {}
    for name in names:
        values = request.POST.getlist(name)
        if any(len(value) > forms.MAX_VALUE_LENGTH for value in values):
            return None
        data[name] = values[0] if len(values) == 1 else values
    return data


def _referring_path(request: HttpRequest) -> str:
    """Return the path of the page the form was sent from, if on this host."""
    from urllib.parse import urlsplit

    referer = request.headers.get("Referer", "")
    if not referer:
        return ""
    parts = urlsplit(referer)
    if parts.netloc and parts.netloc != request.get_host():
        return ""
    return parts.path


def _redirect_target(request: HttpRequest, page_path: str) -> str:
    """Return ``next`` if it is a path on this site, else the form's page, else /."""
    wanted = request.POST.get("next", "")
    if wanted.startswith("/") and url_has_allowed_host_and_scheme(
        wanted, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return wanted
    return page_path or "/"
