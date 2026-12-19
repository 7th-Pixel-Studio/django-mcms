"""
Finding the page for a URL path, including paths with parameters.

A page path may contain parameters in angle brackets::

    /blog/<slug>/          matches /blog/hello-world/   → {"slug": "hello-world"}
    /shop/<int:id>/        matches /shop/42/            → {"id": "42"}

Converters: ``str`` (default: anything but ``/``), ``slug`` (letters, digits,
``-`` and ``_``) and ``int`` (digits). Pages read parameters as
``--url.slug--``, typically in a data context ``lookup``.

Lookup order for a request path: a published page with exactly that path, then
a redirect from that path, then published pages with parameters (the most
specific first: the one with the most fixed text).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache

from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import PageValidationError
from mcms.pages.page import Page

#: ``<name>`` or ``<converter:name>``.
PARAMETER = re.compile(r"<(?:(?P<converter>[a-z]+):)?(?P<name>[A-Za-z_][A-Za-z0-9_]*)>")

CONVERTERS: dict[str, str] = {
    "str": r"[^/]+",
    "slug": r"[-a-zA-Z0-9_]+",
    "int": r"[0-9]+",
}


def is_pattern(path: str) -> bool:
    """Return whether ``path`` has parameters."""
    return "<" in path


def validate_path_pattern(path: str) -> None:
    """
    Check a page path's parameters.

    Raises
    ------
    PageValidationError
        If a parameter is malformed, uses an unknown converter, or repeats a
        name, or the path has stray ``<``/``>``.
    """
    names: list[str] = []
    for match in PARAMETER.finditer(path):
        converter = match.group("converter") or "str"
        if converter not in CONVERTERS:
            raise PageValidationError(
                f"Unknown path converter '{converter}'; use {sorted(CONVERTERS)}."
            )
        names.append(match.group("name"))
    if len(names) != len(set(names)):
        raise PageValidationError("Each path parameter name may be used only once.")
    if "<" in PARAMETER.sub("", path) or ">" in PARAMETER.sub("", path):
        raise PageValidationError(
            "Path parameters are written <name> or <converter:name>, e.g. /blog/<slug>/."
        )


@lru_cache(maxsize=512)
def compile_path(path: str) -> re.Pattern[str]:
    """Return a regular expression matching URLs for the page path ``path``."""
    pattern = ""
    position = 0
    for match in PARAMETER.finditer(path):
        pattern += re.escape(path[position : match.start()])
        converter = CONVERTERS[match.group("converter") or "str"]
        pattern += f"(?P<{match.group('name')}>{converter})"
        position = match.end()
    pattern += re.escape(path[position:])
    return re.compile(pattern)


def specificity(path: str) -> tuple[int, int]:
    """Sort key: more fixed text first, then fewer parameters."""
    fixed = len(PARAMETER.sub("", path))
    return (-fixed, len(PARAMETER.findall(path)))


@dataclass(frozen=True, slots=True)
class PageMatch:
    """A page found for a path, with the values of its path parameters."""

    page: Page
    parameters: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class RedirectMatch:
    """A redirect found for a path."""

    location: str
    permanent: bool


def find_page(path: str, site_id: int) -> PageMatch | RedirectMatch | None:
    """
    Return what serves ``path`` on site ``site_id``.

    Returns
    -------
    PageMatch
        A published page (exact path, or a pattern that matches).
    RedirectMatch
        A redirect from this path.
    None
        Nothing: the caller answers 404.
    """
    from mcms.pages.mapping import page_model_to_domain
    from mcms.pages.models.pages import PageModel
    from mcms.pages.models.redirects import RedirectModel

    published = PageModel.objects.filter(
        site_id=site_id, versions__status=PageStatus.PUBLISHED.value
    ).distinct()

    exact = published.filter(path=path).first()
    if exact is not None:
        page = page_model_to_domain(exact, PageStatus.PUBLISHED)
        if page is not None:
            return PageMatch(page)

    redirect = RedirectModel.objects.filter(site_id=site_id, old_path=path).first()
    if redirect is not None:
        return RedirectMatch(redirect.new_path, redirect.permanent)

    candidates = sorted(
        published.filter(path__contains="<"), key=lambda model: specificity(model.path)
    )
    for model in candidates:
        match = compile_path(model.path).fullmatch(path)
        if match is None:
            continue
        page = page_model_to_domain(model, PageStatus.PUBLISHED)
        if page is not None:
            return PageMatch(page, dict(match.groupdict()))
    return None


def record_path_change(site_id: int, old_path: str, new_path: str) -> None:
    """
    Redirect ``old_path`` to ``new_path`` after a page moved.

    Existing redirects to ``old_path`` are pointed at ``new_path`` (no chains),
    and a redirect *from* ``new_path`` is removed (it would hide the page).
    Paths with parameters are not redirected.
    """
    from mcms.pages.models.redirects import RedirectModel

    if old_path == new_path or is_pattern(old_path) or is_pattern(new_path):
        return
    RedirectModel.objects.filter(site_id=site_id, new_path=old_path).update(
        new_path=new_path
    )
    RedirectModel.objects.filter(site_id=site_id, old_path=new_path).delete()
    RedirectModel.objects.update_or_create(
        site_id=site_id,
        old_path=old_path,
        defaults={"new_path": new_path, "permanent": True},
    )
