"""Tests for ``mcms.core.permissions``: who counts as an MCMS editor."""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Group, Permission
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory

from mcms.core.permissions import (
    EDITOR_APP_LABELS,
    EDITORS_GROUP_NAME,
    editor_required,
    ensure_editors_group,
    is_editor,
)

User = get_user_model()


def _user(
    username: str,
    *,
    staff: bool = True,
    active: bool = True,
    superuser: bool = False,
    editor: bool = False,
) -> Any:
    user = User.objects.create_user(
        username=username,
        password="x",
        is_staff=staff,
        is_active=active,
        is_superuser=superuser,
    )
    if editor:
        group, _created = Group.objects.get_or_create(name=EDITORS_GROUP_NAME)
        user.groups.add(group)
    return user


@editor_required
def _protected_view(request: HttpRequest) -> HttpResponse:
    return HttpResponse("ok")


def _call(user: Any) -> HttpResponse:
    request = RequestFactory().post("/")
    request.user = user
    return _protected_view(request)


# --- is_editor ---------------------------------------------------------------


def test_anonymous_and_missing_users_are_not_editors() -> None:
    assert is_editor(AnonymousUser()) is False
    assert is_editor(None) is False


@pytest.mark.django_db
def test_staff_in_editors_group_is_an_editor() -> None:
    assert is_editor(_user("editor", editor=True)) is True


@pytest.mark.django_db
def test_staff_without_the_group_is_not_an_editor() -> None:
    assert is_editor(_user("staff")) is False


@pytest.mark.django_db
def test_group_member_who_is_not_staff_is_not_an_editor() -> None:
    assert is_editor(_user("member", staff=False, editor=True)) is False


@pytest.mark.django_db
def test_inactive_editor_is_not_an_editor() -> None:
    assert is_editor(_user("inactive", active=False, editor=True)) is False


@pytest.mark.django_db
def test_superuser_is_an_editor_without_the_group() -> None:
    assert is_editor(_user("admin", superuser=True)) is True


# --- editor_required ---------------------------------------------------------


def test_editor_required_answers_anonymous_users_with_401_json() -> None:
    response = _call(AnonymousUser())

    assert response.status_code == 401
    assert "error" in json.loads(response.content)


@pytest.mark.django_db
def test_editor_required_answers_non_editors_with_403_json() -> None:
    response = _call(_user("staff"))

    assert response.status_code == 403
    assert "error" in json.loads(response.content)


@pytest.mark.django_db
def test_editor_required_lets_editors_through() -> None:
    response = _call(_user("editor", editor=True))

    assert response.status_code == 200
    assert response.content == b"ok"


# --- ensure_editors_group ----------------------------------------------------


@pytest.mark.django_db
def test_migrate_creates_the_editors_group() -> None:
    assert Group.objects.filter(name=EDITORS_GROUP_NAME).exists()


@pytest.mark.django_db
def test_editors_group_has_permissions_for_editable_apps_only() -> None:
    group = Group.objects.get(name=EDITORS_GROUP_NAME)
    labels = set(group.permissions.values_list("content_type__app_label", flat=True))

    assert labels <= EDITOR_APP_LABELS
    assert "mcms_pages" in labels
    assert "mcms_plugins" not in labels


@pytest.mark.django_db
def test_ensure_editors_group_is_idempotent() -> None:
    pages = apps.get_app_config("mcms_pages")
    before = Group.objects.get(name=EDITORS_GROUP_NAME).permissions.count()

    ensure_editors_group(app_config=pages)
    ensure_editors_group(app_config=pages)

    assert Group.objects.filter(name=EDITORS_GROUP_NAME).count() == 1
    assert Group.objects.get(name=EDITORS_GROUP_NAME).permissions.count() == before
    assert Permission.objects.filter(content_type__app_label="mcms_pages").exists()
