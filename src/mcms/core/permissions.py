"""
Who may use the MCMS editors and change MCMS content.

An **editor** is an active staff user who is a superuser or a member of the
"MCMS Editors" group. Being staff alone is not enough: staff users can be
given access to other parts of the Django admin without being able to change
pages, layouts, themes or media.

The group is created automatically after ``migrate`` (see
:func:`ensure_editors_group`). Milestone M1b adds per-site assignment on top of
this check.

This module is used by views in several sub-packages, so it only depends on
Django's auth framework.
"""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any, cast

from django.apps import AppConfig
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import (
    AbstractBaseUser,
    AnonymousUser,
    Group,
    Permission,
)
from django.db import DEFAULT_DB_ALIAS
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.urls import reverse

#: Name of the group whose members may edit MCMS content.
EDITORS_GROUP_NAME: str = "MCMS Editors"


def is_editor(user: AbstractBaseUser | AnonymousUser | None) -> bool:
    """
    Return whether ``user`` may use the MCMS editors.

    Parameters
    ----------
    user:
        The user to check, usually ``request.user``.

    Returns
    -------
    bool
        ``True`` for active staff users who are superusers or members of the
        "MCMS Editors" group.
    """
    if user is None or not user.is_authenticated:
        return False
    if not getattr(user, "is_active", False) or not getattr(user, "is_staff", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    groups = getattr(user, "groups", None)
    return groups is not None and groups.filter(name=EDITORS_GROUP_NAME).exists()


def editor_required[V: Callable[..., HttpResponse]](view: V) -> V:
    """
    Allow a function view only for editors; answer everyone else with JSON.

    Editor endpoints are called by the editor's JavaScript, so a refusal is a
    JSON body with an ``error`` message rather than a redirect to a login page:
    401 when nobody is logged in, 403 when the user is not an editor.

    Parameters
    ----------
    view:
        The view function to protect.

    Returns
    -------
    Callable
        The wrapped view.
    """

    @functools.wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            return JsonResponse({"error": "You must be logged in."}, status=401)
        if not is_editor(user):
            return JsonResponse(
                {"error": "You do not have permission to edit MCMS content."},
                status=403,
            )
        return view(request, *args, **kwargs)

    return cast(V, wrapper)


class EditorRequiredMixin(UserPassesTestMixin):
    """
    Allow a class-based view only for editors.

    Anonymous users are redirected to the admin login page; logged-in users who
    are not editors get a 403 response.
    """

    def get_login_url(self) -> str:
        """Return the admin's login page, wherever the admin is included."""
        return reverse("admin:login")

    def test_func(self) -> bool:
        """Return whether the requesting user is an editor."""
        request = cast(HttpRequest, getattr(self, "request"))  # noqa: B009
        return is_editor(request.user)


#: Apps whose models editors may view, add, change and delete in the admin.
#: Plugins are left out on purpose: installing plugins is for superusers only.
EDITOR_APP_LABELS: frozenset[str] = frozenset(
    {
        "mcms_pages",
        "mcms_layouts",
        "mcms_sections",
        "mcms_menus",
        "mcms_design",
        "mcms_files",
        "mcms_templates",
    }
)


def ensure_editors_group(
    app_config: AppConfig | None = None,
    using: str = DEFAULT_DB_ALIAS,
    **kwargs: Any,
) -> None:
    """
    Create the "MCMS Editors" group and give it the admin permissions it needs.

    Connected to Django's ``post_migrate`` signal by ``mcms.core``. The signal is
    sent once per app; each time, the group is created if missing and, when the
    app is in :data:`EDITOR_APP_LABELS`, given every permission for that app's
    models. Django creates an app's permissions earlier in the same signal, so
    they exist by then. Running it again changes nothing.

    Parameters
    ----------
    app_config:
        The app whose migrations just ran.
    using:
        The database alias being migrated.
    **kwargs:
        Other arguments sent with the signal; not used.
    """
    group, _created = Group.objects.using(using).get_or_create(name=EDITORS_GROUP_NAME)
    if app_config is None or app_config.label not in EDITOR_APP_LABELS:
        return
    permissions = Permission.objects.using(using).filter(
        content_type__app_label=app_config.label
    )
    group.permissions.add(*permissions)
