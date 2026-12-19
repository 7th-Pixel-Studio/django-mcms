"""
The editor works wherever its URLs are included (review item C45).

The editor's JavaScript is given its endpoint URLs and the file picker's
URLs by Django, and the login redirect uses the admin's URL name, so a
project may include MCMS under prefixes other than ``admin/``.
"""

from __future__ import annotations

from uuid import UUID

import pytest
from django.test import Client, override_settings
from django.urls import reverse

from mcms.editor.views import operation_url_prefix

PAGE_ID = UUID("00000000-0000-0000-0000-000000000001")

#: MCMS under other prefixes: cms/editor/, cms/files/, backend/ (the admin).
PREFIXED = "tests.urls_prefixed"


def test_endpoint_prefixes_follow_the_default_urlconf() -> None:
    assert operation_url_prefix("tree-operation", "page_id", PAGE_ID) == (
        "/admin/editor/tree/"
    )
    assert operation_url_prefix("layout-operation", "layout_id", PAGE_ID) == (
        "/admin/editor/layout/"
    )
    assert operation_url_prefix("theme-operation", "theme_id", PAGE_ID) == (
        "/admin/editor/theme/"
    )


@override_settings(ROOT_URLCONF=PREFIXED)
def test_endpoint_prefixes_follow_another_urlconf() -> None:
    assert operation_url_prefix("tree-operation", "page_id", PAGE_ID) == (
        "/cms/editor/tree/"
    )
    assert reverse("mcms_files:file_picker") == "/cms/files/picker/"


@pytest.mark.django_db
@override_settings(ROOT_URLCONF=PREFIXED)
def test_anonymous_users_go_to_the_admin_login_wherever_it_is() -> None:
    response = Client().get(f"/cms/editor/pages/{PAGE_ID}/edit/")

    assert response.status_code == 302
    assert response["Location"].startswith("/backend/login/")
