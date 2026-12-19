"""
Layout manager and repository fixes from M1 (review items C12, C13 and R7).

* Layouts created without a tree get their own tree, not a shared one.
* A duplicate identifier is refused, checked against stored layouts.
* ``LayoutRepository.get`` returns ``None`` for a missing layout.
* ``load()`` can be called more than once.
"""

from __future__ import annotations

import pytest
from django.apps import apps

from mcms.layouts.exceptions import LayoutManagerError
from mcms.layouts.layout import MCMSLayout
from mcms.layouts.manager import LayoutManager
from mcms.layouts.registry import LayoutRegistry
from mcms.layouts.repository import LayoutRepository


def test_layouts_created_without_a_tree_do_not_share_one() -> None:
    first = MCMSLayout(name="One", identifier="one")
    second = MCMSLayout(name="Two", identifier="two")

    assert first.render_tree is not second.render_tree


@pytest.mark.django_db
def test_create_new_gives_each_layout_its_own_tree() -> None:
    manager = LayoutManager(LayoutRegistry())

    first = manager.create_new("One", "one")
    second = manager.create_new("Two", "two")

    assert first.render_tree is not second.render_tree


@pytest.mark.django_db
def test_create_new_refuses_a_duplicate_identifier() -> None:
    manager = LayoutManager(LayoutRegistry())
    manager.create_new("Blog", "blog")

    # A second manager (another process) must also see the stored layout.
    with pytest.raises(LayoutManagerError, match="already exists"):
        LayoutManager(LayoutRegistry()).create_new("Blog again", "blog")


@pytest.mark.django_db
def test_repository_get_returns_none_for_a_missing_layout() -> None:
    assert LayoutRepository().get("missing") is None


@pytest.mark.django_db
def test_load_can_run_more_than_once() -> None:
    LayoutManager(LayoutRegistry()).create_new("Blog", "blog")
    manager = LayoutManager(LayoutRegistry())

    manager.load()
    manager.load()

    assert "blog" in manager.layout_registry


def test_layout_admin_finds_the_layout_manager() -> None:
    """The admin used to look for it on an app that did not have it (C12)."""
    config = apps.get_app_config("mcms_layouts")

    assert isinstance(config.layout_manager, LayoutManager)  # type: ignore[attr-defined]
