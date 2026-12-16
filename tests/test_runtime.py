"""
The ``mcms`` runtime (M1).

* Creating the runtime touches no database (it used to load demo data).
* With no active theme, the bundled default theme is used.
* An unknown path is a 404, not a server error.
* Layouts are read from the database each time, so edits made by another
  server process are seen (review item P2).
* ``page_response`` turns a page that cannot be rendered into a 500 page with
  an error id (M2).
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

import pytest
from django.http import Http404
from django.test import RequestFactory

from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.layouts.manager import LayoutManager
from mcms.layouts.registry import LayoutRegistry
from mcms.pages.page import Page
from mcms.pages.routing import PageMatch
from mcms.render.tree import RenderTree
from mcms.runtime import (
    DEFAULT_THEME_PATH,
    MCMSRuntime,
    build_runtime,
    get_runtime,
    reset_runtime,
)

if TYPE_CHECKING:
    from pytest_django import DjangoAssertNumQueries
    from pytest_django.fixtures import SettingsWrapper


@pytest.fixture(autouse=True)
def _fresh_runtime() -> Iterator[None]:
    reset_runtime()
    yield
    reset_runtime()


def test_get_runtime_returns_one_shared_runtime() -> None:
    assert get_runtime() is get_runtime()
    assert isinstance(get_runtime(), MCMSRuntime)


@pytest.mark.django_db
def test_building_the_runtime_runs_no_queries(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    with django_assert_num_queries(0):
        build_runtime()


def test_the_default_theme_ships_with_the_package() -> None:
    assert DEFAULT_THEME_PATH.is_file()


@pytest.mark.django_db
def test_active_theme_falls_back_to_the_bundled_default() -> None:
    runtime = get_runtime()

    assert runtime.active_theme() is runtime.default_theme
    assert runtime.default_theme.identifier == "default"


@pytest.mark.django_db
def test_unknown_path_is_a_404() -> None:
    request = RequestFactory().get("/no-such-page/")

    with pytest.raises(Http404):
        get_runtime().generate_page_html(request)


@pytest.mark.django_db
def test_layouts_are_read_from_the_database_each_time() -> None:
    runtime = get_runtime()
    assert runtime.get_layout("blog") is None

    # Created through a separate manager, as another server process would.
    LayoutManager(LayoutRegistry()).create_new("Blog", "blog")

    layout = runtime.get_layout("blog")
    assert layout is not None
    assert ("blog", "Blog") in runtime.layout_options()


# --- page_response (M2) ---------------------------------------------------------


def _explode(*args: object, **kwargs: object) -> str:
    raise RuntimeError("the theme table is gone")


def _found(request: object) -> PageMatch:
    return PageMatch(
        Page(
            identifier="about",
            title="About",
            slug="about",
            path="/about/",
            render_tree=RenderTree(),
        )
    )


@pytest.mark.django_db
def test_page_response_is_a_404_for_unknown_paths() -> None:
    with pytest.raises(Http404):
        get_runtime().page_response(RequestFactory().get("/no-such-page/"))


@pytest.mark.django_db
def test_page_response_answers_500_with_an_error_id(
    monkeypatch: pytest.MonkeyPatch, settings: SettingsWrapper
) -> None:
    settings.DEBUG = False
    runtime = get_runtime()
    monkeypatch.setattr(runtime, "find", _found)
    monkeypatch.setattr(runtime, "render_page", _explode)
    events = MCMSEventCollector()

    response = runtime.page_response(RequestFactory().get("/about/"), events)

    (event,) = events.events
    assert response.status_code == 500
    assert event.id in response.content.decode()
    assert "the theme table is gone" not in response.content.decode()
    assert event.code == EventCode.RENDER_NODE_FAILED


@pytest.mark.django_db
def test_page_response_raises_when_debug_is_on(
    monkeypatch: pytest.MonkeyPatch, settings: SettingsWrapper
) -> None:
    settings.DEBUG = True
    runtime = get_runtime()
    monkeypatch.setattr(runtime, "find", _found)
    monkeypatch.setattr(runtime, "render_page", _explode)

    with pytest.raises(RuntimeError):
        runtime.page_response(RequestFactory().get("/about/"))
