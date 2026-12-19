"""Tests for ``mcms.sites.services``: site resolution and per-site editing rights."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.http import Http404
from django.test import RequestFactory

from mcms.sites.checks import check_sites_framework
from mcms.sites.exceptions import SiteError
from mcms.sites.models import SiteSettings
from mcms.sites.services import (
    can_edit_site,
    current_site,
    default_site_id,
    editable_site_ids,
    resolve_site_id,
    theme_identifier_for_site,
)

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper

    from tests.sites.conftest import Assign, MakeUser


# --- Site resolution --------------------------------------------------------


def test_default_site_comes_from_site_id(settings: SettingsWrapper) -> None:
    settings.SITE_ID = 7

    assert default_site_id() == 7
    assert resolve_site_id(None) == 7
    assert resolve_site_id(3) == 3


def test_default_site_requires_site_id(settings: SettingsWrapper) -> None:
    settings.SITE_ID = None

    with pytest.raises(SiteError, match="SITE_ID"):
        default_site_id()


@pytest.mark.django_db
def test_current_site_uses_site_id_when_set(site_a: Site, site_b: Site) -> None:
    request = RequestFactory().get("/", HTTP_HOST="b.example.com")

    assert current_site(request) == site_a  # SITE_ID = 1 wins over the host


@pytest.mark.django_db
def test_current_site_uses_the_host_without_site_id(
    settings: SettingsWrapper, site_a: Site, site_b: Site
) -> None:
    settings.SITE_ID = None
    settings.ALLOWED_HOSTS = ["a.example.com", "b.example.com", "c.example.com"]

    request = RequestFactory().get("/", HTTP_HOST="b.example.com")

    assert current_site(request) == site_b


@pytest.mark.django_db
def test_unknown_host_is_a_404(
    settings: SettingsWrapper, site_a: Site, site_b: Site
) -> None:
    settings.SITE_ID = None
    settings.ALLOWED_HOSTS = ["c.example.com"]

    with pytest.raises(Http404):
        current_site(RequestFactory().get("/", HTTP_HOST="c.example.com"))


# --- Editing rights ----------------------------------------------------------


@pytest.mark.django_db
def test_superuser_can_edit_every_site(
    site_a: Site, site_b: Site, make_user: MakeUser
) -> None:
    root = make_user("root", editor=False, superuser=True)

    assert can_edit_site(root, site_a.id)
    assert can_edit_site(root, site_b.id)
    assert editable_site_ids(root) is None


@pytest.mark.django_db
def test_editor_can_edit_only_assigned_sites(
    site_a: Site, site_b: Site, make_user: MakeUser, assign: Assign
) -> None:
    editor = make_user("editor")
    assign(editor, site_a)

    assert can_edit_site(editor, site_a.id)
    assert not can_edit_site(editor, site_b.id)
    assert editable_site_ids(editor) == {site_a.id}


@pytest.mark.django_db
def test_assigned_user_outside_the_editors_group_cannot_edit(
    site_a: Site, make_user: MakeUser, assign: Assign
) -> None:
    staff = make_user("staff", editor=False)
    assign(staff, site_a)

    assert not can_edit_site(staff, site_a.id)
    assert editable_site_ids(staff) == set()


def test_anonymous_users_edit_nothing() -> None:
    assert not can_edit_site(AnonymousUser(), 1)
    assert editable_site_ids(AnonymousUser()) == set()


# --- Settings ---------------------------------------------------------------


@pytest.mark.django_db
def test_site_without_settings_has_no_theme(site_a: Site) -> None:
    assert theme_identifier_for_site(site_a.id) is None


@pytest.mark.django_db
def test_site_settings_name_the_chosen_theme(site_a: Site) -> None:
    from mcms.design.models.theme import ThemeModel

    theme = ThemeModel.objects.create(
        identifier="brand",
        name="Brand",
        description="",
        version="1.0.0",
        author="",
        breakpoints={},
        tokens={},
        styles={},
        metadata={},
    )
    SiteSettings.objects.create(site=site_a, theme=theme)

    assert theme_identifier_for_site(site_a.id) == "brand"


def test_sites_framework_check_passes_when_installed() -> None:
    assert check_sites_framework() == []
