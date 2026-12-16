"""
Only editors may use the editor pages and operation endpoints (review item S1).

The operation endpoints change pages, layouts and themes. Before M1 they only
required a POST, so anyone with a CSRF token could edit or publish.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client
from django.urls import reverse

from mcms.core.permissions import EDITORS_GROUP_NAME

User = get_user_model()

#: (url name, kwarg name) for each endpoint that changes content.
OPERATION_ENDPOINTS: list[tuple[str, str]] = [
    ("mcms_editor:tree-operation", "page_id"),
    ("mcms_editor:theme-operation", "theme_id"),
    ("mcms_editor:layout-operation", "layout_id"),
]

#: (url name, kwarg name) for each editor page.
EDITOR_PAGES: list[tuple[str, str]] = [
    ("mcms_editor:page_edit", "page_id"),
    ("mcms_editor:theme_edit", "theme_id"),
    ("mcms_editor:layout_edit", "layout_id"),
]


def _client_for(*, editor: bool) -> Client:
    """Return a client logged in as a staff user, in the editors group or not."""
    user: Any = User.objects.create_user(
        username=f"user-{uuid4().hex[:8]}", password="x", is_staff=True
    )
    if editor:
        user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
@pytest.mark.parametrize(("name", "kwarg"), OPERATION_ENDPOINTS)
def test_operations_refuse_anonymous_users(name: str, kwarg: str) -> None:
    url = reverse(name, kwargs={kwarg: str(uuid4())})

    response = Client().post(url, data="{}", content_type="application/json")

    assert response.status_code == 401


@pytest.mark.django_db
@pytest.mark.parametrize(("name", "kwarg"), OPERATION_ENDPOINTS)
def test_operations_refuse_staff_who_are_not_editors(name: str, kwarg: str) -> None:
    url = reverse(name, kwargs={kwarg: str(uuid4())})

    response = _client_for(editor=False).post(
        url, data="{}", content_type="application/json"
    )

    assert response.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize(("name", "kwarg"), EDITOR_PAGES)
def test_editor_pages_send_anonymous_users_to_login(name: str, kwarg: str) -> None:
    url = reverse(name, kwargs={kwarg: str(uuid4())})

    response = Client().get(url)

    assert response.status_code == 302
    assert "/admin/login/" in response["Location"]


@pytest.mark.django_db
@pytest.mark.parametrize(("name", "kwarg"), EDITOR_PAGES)
def test_editor_pages_refuse_staff_who_are_not_editors(name: str, kwarg: str) -> None:
    url = reverse(name, kwargs={kwarg: str(uuid4())})

    response = _client_for(editor=False).get(url)

    assert response.status_code == 403
