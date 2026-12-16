"""
Pages and layouts belong to a site (M1b).

* Paths and identifiers are unique within a site, not across sites.
* Lookups are scoped to a site.
* The admin and the editor let editors work only on their assigned sites.
* The public site serves the page of the request's site.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.admin.sites import site as admin_site
from django.contrib.sites.models import Site
from django.db import IntegrityError, transaction
from django.test import Client, RequestFactory
from django.urls import reverse

from mcms.layouts.manager import LayoutManager
from mcms.layouts.registry import LayoutRegistry
from mcms.pages.exceptions import PageRepositoryError
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.serialization import PageSerializer
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime, reset_runtime

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper

    from tests.sites.conftest import Assign, MakeUser


def _page(site: Site, path: str = "/about/", identifier: str = "about") -> Page:
    return Page(
        identifier=identifier,
        title="About",
        slug="about",
        path=path,
        render_tree=RenderTree(root=RenderNode(component_id="container")),
        site_id=site.id,
    )


def _store(site: Site, **kwargs: Any) -> Page:
    page, _model = PageRepository().create(_page(site, **kwargs))
    return page


# --- Uniqueness and lookups ----------------------------------------------------


@pytest.mark.django_db
def test_two_sites_can_use_the_same_path(site_a: Site, site_b: Site) -> None:
    _store(site_a)
    _store(site_b)

    assert PageModel.objects.filter(path="/about/").count() == 2


@pytest.mark.django_db
def test_one_site_cannot_use_a_path_twice(site_a: Site) -> None:
    _store(site_a)

    with pytest.raises(IntegrityError), transaction.atomic():
        _store(site_a, identifier="about-2")


@pytest.mark.django_db
def test_lookups_are_scoped_to_the_site(site_a: Site, site_b: Site) -> None:
    _store(site_a)

    found = PageRepository().get_by_path(path="/about/", status=None, site_id=site_a.id)
    assert found.site_id == site_a.id
    with pytest.raises(PageRepositoryError):
        PageRepository().get_by_path(path="/about/", status=None, site_id=site_b.id)


@pytest.mark.django_db
def test_pages_without_a_site_go_to_the_default_site(site_a: Site) -> None:
    page = _page(site_a)
    page.site_id = None

    stored, _model = PageRepository().create(page)

    assert stored.site_id == 1


@pytest.mark.django_db
def test_layout_identifiers_are_unique_per_site(site_a: Site, site_b: Site) -> None:
    manager = LayoutManager(LayoutRegistry())
    manager.create_new("Main", "main", site_id=site_a.id)
    manager.create_new("Main", "main", site_id=site_b.id)

    assert get_runtime().get_layout("main", site_b.id) is not None
    assert ("main", "Main") in get_runtime().layout_options(site_a.id)


def test_serialization_keeps_layout_and_site() -> None:
    page = Page(
        identifier="x",
        title="X",
        slug="x",
        path="/x/",
        render_tree=RenderTree(root=RenderNode(component_id="container")),
        layout="main",
        site_id=3,
    )

    restored = PageSerializer().from_json(PageSerializer().to_json(page))

    assert restored.layout == "main"
    assert restored.site_id == 3


# --- Admin ----------------------------------------------------------------


@pytest.mark.django_db
def test_page_admin_lists_only_the_editors_sites(
    site_a: Site, site_b: Site, make_user: MakeUser, assign: Assign
) -> None:
    _store(site_a)
    _store(site_b)
    editor = make_user("editor")
    assign(editor, site_a)
    request = RequestFactory().get("/admin/")
    request.user = editor
    page_admin = admin_site._registry[PageModel]

    visible = page_admin.get_queryset(request)

    assert {page.site_id for page in visible} == {site_a.id}
    other = PageModel.objects.get(site=site_b)
    assert not page_admin.has_change_permission(request, other)


# --- Editor ----------------------------------------------------------------


def _client(user: Any) -> Client:
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_editor_opens_pages_of_assigned_sites_only(
    site_a: Site, site_b: Site, make_user: MakeUser, assign: Assign
) -> None:
    reset_runtime()
    page_a = _store(site_a)
    page_b = _store(site_b)
    editor = make_user("editor")
    assign(editor, site_a)
    client = _client(editor)

    allowed = client.get(reverse("mcms_editor:page_edit", args=[page_a.id]))
    refused = client.get(reverse("mcms_editor:page_edit", args=[page_b.id]))

    assert allowed.status_code == 200
    assert refused.status_code == 403


@pytest.mark.django_db
def test_tree_operations_are_refused_on_other_sites(
    site_a: Site, site_b: Site, make_user: MakeUser, assign: Assign
) -> None:
    reset_runtime()
    page_a = _store(site_a)
    page_b = _store(site_b)
    editor = make_user("editor")
    assign(editor, site_a)
    client = _client(editor)
    body = json.dumps({"operation": "save", "layout": None})

    allowed = client.post(
        reverse("mcms_editor:tree-operation", args=[page_a.id]),
        data=body,
        content_type="application/json",
    )
    refused = client.post(
        reverse("mcms_editor:tree-operation", args=[page_b.id]),
        data=body,
        content_type="application/json",
    )

    assert allowed.status_code == 200
    assert refused.status_code == 403


# --- Public pages ----------------------------------------------------------


@pytest.mark.django_db
def test_public_pages_come_from_the_requests_site(
    settings: SettingsWrapper, site_a: Site, site_b: Site
) -> None:
    reset_runtime()
    settings.SITE_ID = None
    settings.ALLOWED_HOSTS = ["a.example.com", "b.example.com"]
    repository = PageRepository()
    for site in (site_a, site_b):
        page = _page(site)
        page.render_tree.add_child(
            parent_id=page.render_tree.root_id,
            child=RenderNode(
                component_id="paragraph", values={"content": f"Hello from {site.name}"}
            ),
        )
        stored, _model = repository.create(page)
        repository.publish(page_id=stored.id)

    html = get_runtime().generate_page_html(
        RequestFactory().get("/about/", HTTP_HOST="b.example.com")
    )

    assert "Hello from Site B" in html
    assert "Hello from Site A" not in html
