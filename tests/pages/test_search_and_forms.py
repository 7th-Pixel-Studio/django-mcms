"""
Site search and form handlers (M3c).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.sites.models import Site
from django.test import Client

from mcms.components.registry import ComponentRegistry
from mcms.data.contexts.base import DataContext, DataContextType
from mcms.pages.forms import FormResult, FormSubmission, form_handlers
from mcms.pages.models.forms import FormSubmissionModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.search import excerpt, extract_text, search_pages
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime, reset_runtime

if TYPE_CHECKING:
    from django.http import HttpRequest
    from pytest_django.fixtures import SettingsWrapper


@pytest.fixture
def site(db: None, settings: SettingsWrapper) -> Site:
    reset_runtime()
    site = Site.objects.get(id=1)
    site.domain, site.name = "testserver", "Example"
    site.save()
    return site


def _publish(site: Site, path: str, *texts: str, **fields: Any) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    for text in texts:
        tree.add_child(
            tree.root_id, RenderNode(component_id="paragraph", values={"content": text})
        )
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=path.strip("/").replace("/", "-") or "home",
            title=fields.pop("title", path.strip("/").title()),
            slug="page",
            path=path,
            render_tree=tree,
            site_id=site.id,
            **fields,
        )
    )
    repository.publish(page.id)
    return page


# --- Text extraction -----------------------------------------------------------------


def test_extract_text_takes_text_fields_but_not_data_or_unknown_components() -> None:
    registry: ComponentRegistry = get_runtime().component_registry
    tree = RenderTree(root=RenderNode(component_id="container"))
    for node in (
        RenderNode("paragraph", {"content": "Visible words"}),
        RenderNode("paragraph", {"content": "--post.title--"}),
        RenderNode("not-installed", {"content": "Hidden"}),
    ):
        tree.add_child(tree.root_id, node)

    text = extract_text(tree, registry)

    assert "Visible words" in text
    assert "post.title" not in text
    assert "Hidden" not in text


def test_excerpt_centres_on_the_match() -> None:
    text = "start " + "filler " * 60 + "needle in the middle " + "filler " * 60

    result = excerpt(text, "needle", length=60)

    assert "needle" in result
    assert result.startswith("…") and result.endswith("…")


# --- Search --------------------------------------------------------------------------------


@pytest.mark.django_db
def test_search_finds_published_pages_by_their_text(site: Site) -> None:
    _publish(site, "/giraffes/", "Giraffes are tall animals")
    _publish(site, "/lions/", "Lions are cats")
    _publish(site, "/secret/", "Giraffes in hiding", noindex=True)

    results = search_pages("giraffes", site.id)

    assert [result["path"] for result in results] == ["/giraffes/"]
    assert "Giraffes are tall" in results[0]["excerpt"]


@pytest.mark.django_db
def test_every_word_must_match_and_empty_search_finds_nothing(site: Site) -> None:
    _publish(site, "/giraffes/", "Giraffes are tall animals")

    assert search_pages("tall giraffes", site.id)
    assert not search_pages("tall lions", site.id)
    assert search_pages("   ", site.id) == []


@pytest.mark.django_db
def test_drafts_are_not_searched(site: Site) -> None:
    PageRepository().create(
        Page(
            identifier="draft",
            title="Draft",
            slug="draft",
            path="/draft/",
            render_tree=RenderTree(root=RenderNode("container")),
            site_id=site.id,
        )
    )

    assert search_pages("draft", site.id) == []


@pytest.mark.django_db
def test_a_search_results_page(site: Site) -> None:
    _publish(site, "/giraffes/", "Giraffes are tall animals", title="Giraffes")
    tree = RenderTree(root=RenderNode(component_id="container"))
    tree.add_child(
        tree.root_id,
        RenderNode(
            component_id="paragraph",
            values={"content": "Result: --result.title-- at --result.path--"},
            data_context=DataContext(
                type=DataContextType.SEARCH,
                source="--query.q--",
                context="result",
                query={},
            ),
        ),
    )
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier="search",
            title="Search",
            slug="search",
            path="/search/",
            render_tree=tree,
            site_id=site.id,
        )
    )
    repository.publish(page.id)

    html = Client().get("/search/", {"q": "tall"}).content.decode()

    assert "Result: Giraffes at /giraffes/" in html


# --- Forms -----------------------------------------------------------------------------------


@pytest.mark.django_db
def test_the_store_handler_saves_submissions(site: Site) -> None:
    response = Client().post(
        "/forms/store/",
        {"form": "contact", "email": "a@example.com", "topics": ["a", "b"]},
        HTTP_REFERER="http://testserver/contact/",
    )

    submission = FormSubmissionModel.objects.get()
    assert response.status_code == 302
    assert response["Location"] == "/contact/?form=sent"
    assert submission.form == "contact"
    assert submission.page_path == "/contact/"
    assert submission.data == {"email": "a@example.com", "topics": ["a", "b"]}


@pytest.mark.django_db
def test_json_requests_get_json(site: Site) -> None:
    response = Client().post(
        "/forms/store/", {"email": "a@example.com"}, HTTP_ACCEPT="application/json"
    )

    assert response.status_code == 200
    assert json.loads(response.content)["ok"] is True


@pytest.mark.django_db
def test_the_honeypot_drops_bots_quietly(site: Site) -> None:
    response = Client().post(
        "/forms/store/",
        {"email": "x", "website": "http://spam"},
        HTTP_ACCEPT="application/json",
    )

    assert response.status_code == 200
    assert not FormSubmissionModel.objects.exists()


@pytest.mark.django_db
def test_next_must_be_a_path_on_this_site(site: Site) -> None:
    inside = Client().post("/forms/store/", {"next": "/thanks/"})
    outside = Client().post("/forms/store/", {"next": "https://evil.example/"})

    assert inside["Location"] == "/thanks/?form=sent"
    assert outside["Location"] == "/?form=sent"


@pytest.mark.django_db
def test_oversized_forms_are_refused(site: Site) -> None:
    response = Client().post(
        "/forms/store/", {"text": "x" * 6000}, HTTP_ACCEPT="application/json"
    )

    assert response.status_code == 400
    assert not FormSubmissionModel.objects.exists()


@pytest.mark.django_db
def test_unknown_handlers_are_404_and_get_is_405(site: Site) -> None:
    assert Client().post("/forms/nope/", {}).status_code == 404
    assert Client().get("/forms/store/").status_code == 405


@pytest.mark.django_db
def test_custom_handlers_and_their_failures(site: Site) -> None:
    def picky(request: HttpRequest, submission: FormSubmission) -> FormResult:
        if "email" not in submission.data:
            return FormResult(ok=False, message="Missing", errors={"email": "Required"})
        return FormResult(message="Done")

    def broken(request: HttpRequest, submission: FormSubmission) -> FormResult:
        raise RuntimeError("crm down")

    form_handlers.register("picky", picky)
    form_handlers.register("broken", broken)
    try:
        client = Client()
        refused = client.post("/forms/picky/", {}, HTTP_ACCEPT="application/json")
        failed = client.post("/forms/broken/", {}, HTTP_ACCEPT="application/json")
        redirected = client.post("/forms/broken/", {})
    finally:
        form_handlers.unregister("picky")
        form_handlers.unregister("broken")

    assert refused.status_code == 422
    assert json.loads(refused.content)["errors"] == {"email": "Required"}
    assert failed.status_code == 500
    assert "error id" in json.loads(failed.content)["message"]
    assert "crm down" not in failed.content.decode()
    assert redirected["Location"] == "/?form=error"


@pytest.mark.django_db
def test_forms_need_the_csrf_token(site: Site) -> None:
    response = Client(enforce_csrf_checks=True).post("/forms/store/", {"a": "b"})

    assert response.status_code == 403
