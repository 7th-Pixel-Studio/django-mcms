"""
Theme repository errors (M1): missing themes raise ``ThemeRepositoryError``.

The repository used to raise Django's ``DoesNotExist`` (or ``AttributeError``
when no theme was active), so callers could not handle a missing theme.
"""

from __future__ import annotations

from uuid import uuid4

import pytest
from django.apps import apps

from mcms.design.exceptions import ThemeRepositoryError
from mcms.design.repository import ThemeRepository


def _repository() -> ThemeRepository:
    manager = apps.get_app_config("mcms_design").manager  # type: ignore[attr-defined]
    return ThemeRepository(manager.importer, manager.exporter)


@pytest.mark.django_db
def test_get_missing_identifier_raises_theme_repository_error() -> None:
    with pytest.raises(ThemeRepositoryError, match="No theme exists"):
        _repository().get(identifier="missing")


@pytest.mark.django_db
def test_get_missing_id_raises_theme_repository_error() -> None:
    with pytest.raises(ThemeRepositoryError, match="No theme exists"):
        _repository().get_by_id(theme_id=uuid4())


@pytest.mark.django_db
def test_get_active_without_an_active_theme_raises_theme_repository_error() -> None:
    with pytest.raises(ThemeRepositoryError, match="No theme is marked active"):
        _repository().get_active()
