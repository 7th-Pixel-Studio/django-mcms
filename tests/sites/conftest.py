"""Shared fixtures for site tests: two sites, and users with different roles."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site

from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.sites.models import SiteSettings

User = get_user_model()


@pytest.fixture
def site_a(db: None) -> Site:
    """Site 1 (created by migrate), renamed for readability."""
    site = Site.objects.get(id=1)
    site.domain, site.name = "a.example.com", "Site A"
    site.save()
    return site


@pytest.fixture
def site_b(db: None) -> Site:
    """A second site."""
    return Site.objects.create(domain="b.example.com", name="Site B")


MakeUser = Callable[..., Any]
Assign = Callable[[Any, Site], None]


@pytest.fixture
def make_user(db: None) -> MakeUser:
    """Return a function that creates a staff user, optionally an MCMS editor."""

    def make(username: str, *, editor: bool = True, superuser: bool = False) -> Any:
        user = User.objects.create_user(
            username=username, password="x", is_staff=True, is_superuser=superuser
        )
        if editor:
            user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
        return user

    return make


@pytest.fixture
def assign(db: None) -> Assign:
    """Return a function that makes a user one of a site's editors."""

    def assign_editor(user: Any, site: Site) -> None:
        settings_row, _created = SiteSettings.objects.get_or_create(site=site)
        settings_row.editors.add(user)

    return assign_editor
