"""
The theme admin (C71): the active theme is marked in the list, and ticking
**Active** on a theme makes it the only active one.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.apps import apps
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from mcms.design.admin import DEFAULT_THEME_PATH, ThemeAdmin
from mcms.design.models.theme import ThemeModel
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme


def _repository() -> ThemeRepository:
    manager = apps.get_app_config("mcms_design").manager  # type: ignore[attr-defined]
    return ThemeRepository(manager.importer, manager.exporter)


def _theme(identifier: str) -> ThemeModel:
    manager = apps.get_app_config("mcms_design").manager  # type: ignore[attr-defined]
    base = manager.importer.import_file(DEFAULT_THEME_PATH)
    theme = Theme(
        identifier=identifier,
        name=identifier.title(),
        description="",
        version="1.0.0",
        author="Test",
        breakpoints=base.breakpoints,
        tokens=base.tokens,
        styles=base.styles,
        metadata=base.metadata,
        animations=base.animations,
    )
    _theme, model = _repository().create(theme)
    return model


@pytest.fixture
def admin_client(db: None) -> Client:
    user: Any = get_user_model().objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_ticking_active_unticks_the_other_themes(admin_client: Client) -> None:
    first = _theme("first")
    second = _theme("second")
    _repository().set_active(first.id)

    response = admin_client.post(
        reverse("admin:mcms_design_thememodel_change", args=[second.pk]),
        {
            "identifier": "second",
            "name": "Second",
            "description": "x",
            "version": "1.0.0",
            "author": "Test",
            "active": "on",
        },
    )

    assert response.status_code == 302
    assert list(ThemeModel.objects.filter(active=True)) == [second]


@pytest.mark.django_db
def test_the_list_marks_the_active_theme(admin_client: Client) -> None:
    theme = _theme("first")
    _repository().set_active(theme.id)

    theme.refresh_from_db()
    assert ThemeAdmin(ThemeModel, admin.site).is_active(theme) is True
    html = admin_client.get(reverse("admin:mcms_design_thememodel_changelist")).content
    assert b"Active (default)" in html
