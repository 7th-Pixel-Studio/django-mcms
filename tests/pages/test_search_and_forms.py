"""
Site search and form handlers (M3c).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core import mail
from django.test import Client
from django.urls import reverse

from mcms.components.registry import ComponentRegistry
from mcms.data.contexts.base import DataContext, DataContextType
from mcms.pages.forms import HONEYPOT_FIELD, FormResult, FormSubmission, form_handlers
from mcms.pages.models.forms import FormSubmissionModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.search import excerpt, extract_text, search_pages
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime, reset_runtime
from mcms.sites.models import SiteSettings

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
        {"email": "x", HONEYPOT_FIELD: "http://spam"},
        HTTP_ACCEPT="application/json",
    )

    assert response.status_code == 200
    assert not FormSubmissionModel.objects.exists()


@pytest.mark.django_db
def test_a_real_website_field_is_kept(site: Site) -> None:
    """The trap has its own name: a form may ask for a website."""
    Client().post("/forms/store/", {"website": "https://example.org"})

    assert FormSubmissionModel.objects.get().data == {"website": "https://example.org"}


@pytest.mark.django_db
def test_every_post_form_carries_the_trap_hidden_from_people(site: Site) -> None:
    tree = RenderTree(root=RenderNode(component_id="container"))
    tree.add_child(
        tree.root_id,
        RenderNode("form", {"action": "/forms/store/", "method": "post"}),
    )
    tree.add_child(tree.root_id, RenderNode("form", {"action": "/s/", "method": "get"}))
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier="contact",
            title="Contact",
            slug="contact",
            path="/contact/",
            render_tree=tree,
            site_id=site.id,
        )
    )
    repository.publish(page.id)

    html = Client().get("/contact/").content.decode()

    assert html.count(f'name="{HONEYPOT_FIELD}"') == 1  # the POST form only
    assert 'aria-hidden="true"' in html and 'tabindex="-1"' in html


@pytest.mark.django_db
def test_too_many_submissions_are_refused(
    site: Site, settings: SettingsWrapper
) -> None:
    settings.MCMS_FORMS_RATE_LIMIT = (2, 60)
    client = Client()

    answers = [
        client.post("/forms/store/", {"n": str(n)}, HTTP_ACCEPT="application/json")
        for n in range(3)
    ]
    other_visitor = Client(REMOTE_ADDR="10.0.0.9").post(
        "/forms/store/", {"n": "x"}, HTTP_ACCEPT="application/json"
    )

    assert [answer.status_code for answer in answers] == [200, 200, 429]
    assert "Too many submissions" in json.loads(answers[2].content)["message"]
    assert other_visitor.status_code == 200
    assert FormSubmissionModel.objects.count() == 3


@pytest.mark.django_db
def test_the_limit_can_be_turned_off(site: Site, settings: SettingsWrapper) -> None:
    settings.MCMS_FORMS_RATE_LIMIT = None
    client = Client()

    codes = {client.post("/forms/store/", {"n": "1"}).status_code for _ in range(8)}

    assert codes == {302}


@pytest.mark.django_db
def test_behind_a_proxy_the_forwarded_address_counts(
    site: Site, settings: SettingsWrapper
) -> None:
    settings.MCMS_FORMS_RATE_LIMIT = (1, 60)
    settings.MCMS_FORMS_CLIENT_IP_HEADER = "X-Forwarded-For"
    client = Client()

    first = client.post("/forms/store/", {}, HTTP_X_FORWARDED_FOR="1.1.1.1, 10.0.0.1")
    second = client.post("/forms/store/", {}, HTTP_X_FORWARDED_FOR="2.2.2.2")
    again = client.post("/forms/store/", {}, HTTP_X_FORWARDED_FOR="1.1.1.1")

    assert (first.status_code, second.status_code, again.status_code) == (302, 302, 302)
    assert again["Location"].endswith("form=error")


@pytest.mark.django_db
def test_accepted_submissions_are_emailed_to_the_site(
    site: Site, settings: SettingsWrapper
) -> None:
    SiteSettings.objects.update_or_create(
        site=site, defaults={"form_notify_emails": "team@example.com, boss@example.com"}
    )

    Client().post(
        "/forms/store/",
        {"form": "contact", "name": "Ann", "email": "ann@example.org", "message": "Hi"},
        HTTP_REFERER="http://testserver/contact/",
    )

    (message,) = mail.outbox
    assert message.to == ["team@example.com", "boss@example.com"]
    assert message.reply_to == ["ann@example.org"]
    assert "contact" in message.subject and "Example" in message.subject
    assert "name: Ann" in message.body and "Page: /contact/" in message.body


@pytest.mark.django_db
def test_the_setting_is_used_when_the_site_has_no_addresses(
    site: Site, settings: SettingsWrapper
) -> None:
    settings.MCMS_FORMS_NOTIFY_EMAILS = ["owner@example.com", "not an address"]

    Client().post("/forms/store/", {"email": "bad"})

    (message,) = mail.outbox
    assert message.to == ["owner@example.com"]
    assert message.reply_to == []


@pytest.mark.django_db
def test_no_mail_for_refused_or_trapped_submissions(
    site: Site, settings: SettingsWrapper
) -> None:
    settings.MCMS_FORMS_NOTIFY_EMAILS = ["owner@example.com"]

    Client().post("/forms/store/", {HONEYPOT_FIELD: "spam"})
    Client().post("/forms/store/", {"text": "x" * 6000})

    assert mail.outbox == []


@pytest.mark.django_db
def test_a_failing_mail_server_does_not_lose_the_submission(
    site: Site, settings: SettingsWrapper, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MCMS_FORMS_NOTIFY_EMAILS = ["owner@example.com"]

    def refuse(*args: Any, **kwargs: Any) -> int:
        raise OSError("mail server down")

    monkeypatch.setattr("django.core.mail.EmailMessage.send", refuse)

    response = Client().post(
        "/forms/store/", {"n": "1"}, HTTP_ACCEPT="application/json"
    )

    assert response.status_code == 200
    assert json.loads(response.content)["ok"] is True
    assert FormSubmissionModel.objects.count() == 1


@pytest.mark.django_db
def test_the_admin_lists_what_was_submitted(site: Site) -> None:
    FormSubmissionModel.objects.create(
        site=site,
        form="contact",
        page_path="/contact/",
        data={"name": "Ann <b>", "message": "Hello " * 40, "topics": ["a", "b"]},
    )
    admin_user = get_user_model().objects.create_superuser("root", "r@example.com", "x")
    client = Client()
    client.force_login(admin_user)

    html = client.get(
        reverse("admin:mcms_pages_formsubmissionmodel_changelist")
    ).content
    page = html.decode()

    assert "<strong>name</strong>: Ann &lt;b&gt;" in page
    assert "<strong>topics</strong>: a, b" in page
    assert "…" in page  # the long message is shortened in the list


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


def test_search_text_leaves_out_elements_not_everyone_sees() -> None:
    """M10: members-only text is never stored for search."""
    from mcms.components.builtin import register_builtin_components
    from mcms.components.registry import ComponentRegistry
    from mcms.pages.search import extract_text

    registry = ComponentRegistry()
    register_builtin_components(registry)
    tree = RenderTree(root=RenderNode("container"))
    secret = RenderNode("section", {"access": "signed_in"})
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": "Public"}))
    tree.add_child(tree.root_id, secret)
    tree.add_child(secret.id, RenderNode("paragraph", {"content": "Members only"}))

    assert extract_text(tree, registry) == "Public"
