"""
"Page not found": MCMS's default page and the site's own 404 page (C61).

A path without a page answered with Django's bare 404 page. MCMS now answers
with the site's 404 page (Site settings), rendered at the requested address
with status 404, or with its default page in the site's theme.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.contrib.sites.models import Site
from django.test import Client, RequestFactory

from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime
from mcms.sites.admin import _page_choices
from mcms.sites.models import SiteSettings
from mcms.views import not_found

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


@pytest.fixture
def site(db: None, settings: SettingsWrapper) -> Site:
    reset_runtime()
    site = Site.objects.get(id=1)
    site.domain, site.name = "testserver", "Example"
    site.save()
    return site


def _page(site: Site, path: str, text: str, *, publish: bool = True) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": text}))
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=path.strip("/").replace("/", "-") or "home",
            title=text,
            slug="page",
            path=path,
            render_tree=tree,
            site_id=site.id,
        )
    )
    if publish:
        repository.publish(page.id)
    return page


def _use_404_page(site: Site, path: str) -> None:
    SiteSettings.objects.update_or_create(site=site, defaults={"not_found_path": path})


@pytest.mark.django_db
def test_the_default_page_is_a_themed_404(site: Site) -> None:
    response = Client().get("/nothing-here/")
    html = response.content.decode()

    assert response.status_code == 404
    assert "Page not found" in html
    assert '<a id="' in html and 'href="/"' in html
    assert "<style>" in html  # the theme's CSS
    assert 'content="noindex' in html


@pytest.mark.django_db
def test_the_sites_404_page_is_shown_at_the_requested_address(site: Site) -> None:
    _page(site, "/not-found/", "Our own 404 page")
    _use_404_page(site, "/not-found/")

    response = Client().get("/no/such/page/")

    assert response.status_code == 404
    assert "Our own 404 page" in response.content.decode()


@pytest.mark.django_db
def test_an_unpublished_404_page_falls_back_to_the_default(site: Site) -> None:
    _page(site, "/not-found/", "Draft 404", publish=False)
    _use_404_page(site, "/not-found/")

    response = Client().get("/missing/")

    assert response.status_code == 404
    assert "Draft 404" not in response.content.decode()
    assert "Page not found" in response.content.decode()


@pytest.mark.django_db
def test_a_missing_required_record_shows_the_404_page(site: Site) -> None:
    _page(site, "/not-found/", "Our own 404 page")
    _use_404_page(site, "/not-found/")

    # The 404 page itself is still a normal page at its own path.
    assert Client().get("/not-found/").status_code == 200
    response = Client().get("/also/missing/")
    assert "Our own 404 page" in response.content.decode()


@pytest.mark.django_db
def test_the_404_page_is_not_in_the_sitemap(site: Site) -> None:
    _page(site, "/about/", "About")
    _page(site, "/not-found/", "Our own 404 page")
    _use_404_page(site, "/not-found/")

    sitemap = Client().get("/sitemap.xml").content.decode()

    assert "/about/" in sitemap
    assert "/not-found/" not in sitemap


@pytest.mark.django_db
def test_the_django_404_handler_uses_the_same_page(site: Site) -> None:
    request = RequestFactory().get("/admin-ish/thing/", HTTP_HOST="testserver")

    response = not_found(request, Exception("not found"))

    assert response.status_code == 404
    assert "Page not found" in response.content.decode()


@pytest.mark.django_db
def test_the_admin_offers_the_sites_pages_without_parameters(site: Site) -> None:
    _page(site, "/not-found/", "Our own 404 page")
    _page(site, "/dest/<title>/", "Destination")

    choices = dict(_page_choices(site.id, ""))

    assert choices[""] == "MCMS default page"
    assert "/not-found/" in choices
    assert "/dest/<title>/" not in choices
    assert "/gone/" in dict(_page_choices(site.id, "/gone/"))
