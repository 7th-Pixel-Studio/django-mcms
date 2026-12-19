"""
Finding the current site, its settings, and who may edit it.

Two ways of running MCMS are supported:

* **One site:** set ``SITE_ID`` in settings. Everything belongs to that site.
* **Several sites:** leave ``SITE_ID`` unset and create one Django ``Site`` per
  domain. The site is chosen from the request's host name.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, AnonymousUser
from django.contrib.sites.models import Site
from django.contrib.sites.shortcuts import get_current_site
from django.http import Http404, HttpRequest

from mcms.core.permissions import is_editor
from mcms.sites.exceptions import SiteError
from mcms.sites.models import SiteSettings


def default_site_id() -> int:
    """
    Return ``settings.SITE_ID``: the site used when none is given.

    Raises
    ------
    SiteError
        If ``SITE_ID`` is not set (an installation with several sites must say
        which site each page or layout belongs to).
    """
    site_id = getattr(settings, "SITE_ID", None)
    if site_id is None:
        raise SiteError(
            "No site was given and SITE_ID is not set. With several sites, "
            "pass the site explicitly."
        )
    return int(site_id)


def resolve_site_id(site_id: int | None) -> int:
    """Return ``site_id``, or :func:`default_site_id` when it is ``None``."""
    return site_id if site_id is not None else default_site_id()


def current_site(request: HttpRequest) -> Site:
    """
    Return the site a request is for.

    Uses ``SITE_ID`` when set, otherwise the request's host name.

    Raises
    ------
    Http404
        If no site matches the host name.
    """
    try:
        site = get_current_site(request)
    except Site.DoesNotExist as error:
        raise Http404(f"No site is configured for {request.get_host()}.") from error
    if not isinstance(site, Site):  # RequestSite: the sites app is not installed
        raise SiteError('MCMS needs "django.contrib.sites" in INSTALLED_APPS.')
    return site


def site_settings(site_id: int) -> SiteSettings | None:
    """Return the MCMS settings of a site, or ``None`` if it has none."""
    return SiteSettings.objects.select_related("theme").filter(site_id=site_id).first()


def theme_identifier_for_site(site_id: int) -> str | None:
    """Return the identifier of the theme chosen for a site, if one is chosen."""
    found = site_settings(site_id)
    if found is None or found.theme is None:
        return None
    return str(found.theme.identifier)


def not_found_path_for_site(site_id: int) -> str:
    """Return the path of the site's 404 page, or ``""`` for MCMS's default."""
    found = site_settings(site_id)
    return str(found.not_found_path or "").strip() if found is not None else ""


def form_notification_emails(site_id: int) -> list[str]:
    """Return the site's form notification addresses (Site settings), as typed."""
    found = site_settings(site_id)
    text = str(found.form_notify_emails or "") if found is not None else ""
    return [
        part.strip() for part in text.replace(",", "\n").splitlines() if part.strip()
    ]


def can_edit_site(user: AbstractBaseUser | AnonymousUser | None, site_id: int) -> bool:
    """
    Return whether ``user`` may edit the pages and layouts of a site.

    Superusers may edit every site. Other users must be MCMS editors and be
    listed among the site's editors.
    """
    if not is_editor(user) or user is None:
        return False
    if getattr(user, "is_superuser", False):
        return True
    return SiteSettings.objects.filter(site_id=site_id, editors=user.pk).exists()


def editable_site_ids(user: AbstractBaseUser | AnonymousUser | None) -> set[int] | None:
    """
    Return the ids of the sites ``user`` may edit.

    Returns ``None`` for superusers, meaning every site, and an empty set for
    users who may edit none.
    """
    if not is_editor(user) or user is None:
        return set()
    if getattr(user, "is_superuser", False):
        return None
    return set(
        SiteSettings.objects.filter(editors=user.pk).values_list("site_id", flat=True)
    )
