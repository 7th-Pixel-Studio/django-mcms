"""
Plugin admin access and plugin manager errors (M1).

* Only superusers can see or change plugins in the admin, because plugins add
  code that runs on every page.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.admin.sites import site
from django.contrib.auth import get_user_model
from django.test import RequestFactory

from mcms.plugins.models.plugin import PluginModel

User = get_user_model()


def _request(user: Any) -> Any:
    request = RequestFactory().get("/admin/")
    request.user = user
    return request


@pytest.mark.django_db
def test_plugin_admin_is_for_superusers_only() -> None:
    admin = site._registry[PluginModel]
    staff = User.objects.create_user(username="staff", password="x", is_staff=True)
    superuser = User.objects.create_superuser(username="root", password="x")

    assert not admin.has_module_permission(_request(staff))
    assert not admin.has_view_permission(_request(staff))
    assert not admin.has_add_permission(_request(staff))
    assert admin.has_module_permission(_request(superuser))
    assert admin.has_add_permission(_request(superuser))
