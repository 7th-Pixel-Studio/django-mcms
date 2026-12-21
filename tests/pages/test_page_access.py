"""
Who may see a page (M10): the page's rule is checked for every request;
visitors it refuses are sent to sign in, to another page, or get a 404 or
"no access"; locked pages and members-only elements stay out of the sitemap
and search; and answers that depend on the visitor are private.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.test import Client

from mcms.core.access import AccessRule, Audience, LockedAction, PageAccess
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.search import search_pages
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


def tier_of(request: Any) -> dict[str, object]:
    """A project's viewer function (MCMS_VIEWER_CONTEXT in a test)."""
    return {"tier": "gold" if request.user.get_username() == "gold" else "free"}


@pytest.fixture
def site(db: None, settings: SettingsWrapper) -> Site:
    reset_runtime()
    settings.LOGIN_URL = "/accounts/login/"
    site = Site.objects.get(id=1)
    site.domain, site.name = "testserver", "Example"
    site.save()
    return site


def _publish(site: Site, path: str, *children: RenderNode, **fields: Any) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    for child in children:
        tree.add_child(tree.root_id, child)
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=path.strip("/").replace("/", "-") or "home",
            title=fields.pop("title", path.strip("/").title() or "Home"),
            slug="page",
            path=path,
            render_tree=tree,
            site_id=site.id,
            **fields,
        )
    )
    repository.publish(page.id)
    return page


def _text(content: str, **values: Any) -> RenderNode:
    return RenderNode("paragraph", {"content": content, **values})


def _client(username: str = "", *groups: str) -> Client:
    client = Client()
    if username:
        user: Any = get_user_model().objects.create_user(username, password="x")
        for name in groups:
            user.groups.add(Group.objects.get_or_create(name=name)[0])
        client.force_login(user)
    return client


MEMBERS = PageAccess(AccessRule(Audience.GROUPS, groups=("Members",)))


@pytest.mark.django_db
def test_guests_are_sent_to_sign_in(site: Site) -> None:
    _publish(site, "/members/", _text("Inside"), access=MEMBERS)

    response = _client().get("/members/?x=1")

    assert response.status_code == 302
    assert response["Location"] == "/accounts/login/?next=/members/%3Fx%3D1"
    assert "private" in response["Cache-Control"]


@pytest.mark.django_db
def test_signed_in_visitors_without_access_get_no_access(site: Site) -> None:
    _publish(site, "/members/", _text("Inside"), access=MEMBERS)

    response = _client("ann").get("/members/")

    assert response.status_code == 403
    content = response.content.decode()
    assert "No access" in content and "Inside" not in content


@pytest.mark.django_db
def test_members_see_the_page_and_it_is_private(site: Site) -> None:
    _publish(site, "/members/", _text("Inside"), access=MEMBERS)

    response = _client("ann", "Members").get("/members/")

    assert response.status_code == 200
    assert "Inside" in response.content.decode()
    assert "private" in response["Cache-Control"]
    assert "Cookie" in response["Vary"]


@pytest.mark.django_db
def test_other_locked_actions(site: Site) -> None:
    rule = AccessRule(Audience.SIGNED_IN)
    _publish(
        site,
        "/course/",
        _text("Lesson"),
        access=PageAccess(rule, LockedAction.PAGE, locked_page="/join/"),
    )
    _publish(
        site,
        "/hidden/",
        _text("Hidden"),
        access=PageAccess(rule, LockedAction.NOT_FOUND),
    )

    sent = _client().get("/course/")
    hidden = _client().get("/hidden/")

    assert sent.status_code == 302
    assert sent["Location"] == "/join/?next=%2Fcourse%2F"
    assert hidden.status_code == 404
    assert "Hidden" not in hidden.content.decode()


@pytest.mark.django_db
def test_elements_are_shown_per_visitor(site: Site) -> None:
    _publish(
        site,
        "/news/",
        _text("Teaser"),
        _text("Full story", access="signed_in"),
        _text("Sign in to read on", access="guests"),
    )

    guest = _client().get("/news/").content.decode()
    member = _client("ann").get("/news/")

    assert "Teaser" in guest and "Sign in to read on" in guest
    assert "Full story" not in guest
    assert "Full story" in member.content.decode()
    assert "Sign in to read on" not in member.content.decode()
    assert "private" in member["Cache-Control"]


@pytest.mark.django_db
def test_pages_without_rules_stay_cacheable(site: Site) -> None:
    _publish(site, "/about/", _text("About us"))

    response = _client("ann").get("/about/")

    assert response.status_code == 200
    assert "private" not in response.get("Cache-Control", "")


@pytest.mark.django_db
def test_a_condition_on_a_projects_viewer_field(
    site: Site, settings: SettingsWrapper
) -> None:
    settings.MCMS_VIEWER_CONTEXT = "tests.pages.test_page_access.tier_of"
    gold_only = AccessRule(Audience.CONDITION, field="tier", value="gold")
    _publish(
        site,
        "/gold/",
        _text("Gold content"),
        _text("Your tier: --viewer.tier--"),
        access=PageAccess(gold_only, LockedAction.NOT_FOUND),
    )

    assert _client("ann").get("/gold/").status_code == 404
    page = _client("gold").get("/gold/").content.decode()
    assert "Gold content" in page and "Your tier: gold" in page


@pytest.mark.django_db
def test_locked_pages_and_members_text_stay_out_of_sitemap_and_search(
    site: Site,
) -> None:
    _publish(site, "/members/", _text("Secret plans"), access=MEMBERS, title="Plans")
    _publish(
        site,
        "/open/",
        _text("Public notes"),
        _text("Hidden plans", access="signed_in"),
        title="Open",
    )

    sitemap = _client().get("/sitemap.xml").content.decode()

    assert "/members/" not in sitemap and "/open/" in sitemap
    assert search_pages("plans", site.id) == []
    assert [found["path"] for found in search_pages("public", site.id)] == ["/open/"]


@pytest.mark.django_db
def test_the_admin_saves_who_can_see_a_page(site: Site) -> None:
    from django.urls import reverse

    admin: Any = get_user_model().objects.create_superuser("admin", "a@x.com", "x")
    client = Client()
    client.force_login(admin)
    page = _publish(site, "/members/", _text("Inside"))
    url = reverse("admin:mcms_pages_pagemodel_change", args=[page.id])
    form = {
        "site": site.id,
        "title": "Members",
        "identifier": "members",
        "slug": "members",
        "path": "/members/",
        "description": "",
        "language": "",
        "access_audience": "groups",
        "access_groups": "Members, Board",
        "access_operator": "equals",
        "locked": "page",
        "locked_page": "/join/",
    }

    response = client.post(url, form)
    assert response.status_code == 302
    stored = PageModel.objects.get(id=page.id).access
    assert stored == {
        "audience": "groups",
        "groups": ["Members", "Board"],
        "locked": "page",
        "locked_page": "/join/",
    }

    form["access_groups"] = ""
    refused = client.post(url, form)
    assert refused.status_code == 200
    assert "Name at least one group" in refused.content.decode()
