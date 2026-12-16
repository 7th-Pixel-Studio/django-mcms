"""
Public views: every published page, the sitemap and robots.txt.

Include :mod:`mcms.urls` **last** in your project's URLs: its page route
matches every path, so anything listed after it is never reached.
"""

from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape

from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_safe

from mcms.pages.enums import PageStatus
from mcms.pages.routing import is_pattern
from mcms.runtime import get_runtime
from mcms.sites.services import current_site


@require_safe
def page(request: HttpRequest) -> HttpResponse:
    """Serve the published page (or redirect) for ``request.path``; else 404."""
    return get_runtime().page_response(request)


@require_safe
def sitemap(request: HttpRequest) -> HttpResponse:
    """
    Return ``sitemap.xml`` for the request's site.

    Lists published pages, except pages marked "noindex" and pages whose path
    has parameters (their URLs depend on data).
    """
    from mcms.pages.models.pages import PageModel

    site = current_site(request)
    models = (
        PageModel.objects.filter(
            site_id=site.id,
            noindex=False,
            versions__status=PageStatus.PUBLISHED.value,
        )
        .distinct()
        .order_by("path")
    )
    entries: list[str] = []
    for model in models:
        if is_pattern(model.path):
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
