"""
Public pages (M3b): the page route, path parameters, redirects, the HTML
document, the sitemap and robots.txt.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.sites.models import Site
from django.test import Client

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.pages.models.pages import PageModel
from mcms.pages.models.redirects import RedirectModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


@pytest.fixture
def site(db: None, settings: SettingsWrapper) -> Site:
    reset_runtime()
    settings.LANGUAGE_CODE = "en"
    site = Site.objects.get(id=1)
    site.domain, site.name = "testserver", "Example"
    site.save()
    return site


def _publish(
    site: Site,
    path: str,
    *children: RenderNode,
    identifier: str | None = None,
    **fields: Any,
) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    for child in children:
        tree.add_child(tree.root_id, child)
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=identifier or path.strip("/").replace("/", "-") or "home",
            title=fields.pop("title", "About"),
            slug="page",
            path=path,
            render_tree=tree,
            site_id=site.id,
            **fields,
        )
    )
    repository.publish(page.id)
    return page


def _text(value: str, **kwargs: Any) -> RenderNode:
    return RenderNode(component_id="paragraph", values={"content": value}, **kwargs)


# --- The page route --------------------------------------------------------------


@pytest.mark.django_db
def test_published_pages_are_full_html_documents(site: Site) -> None:
    _publish(
        site,
        "/about/",
        _text("Hello"),
        description="All about us.",
        language="fr",
    )

    response = Client().get("/about/")
    html = response.content.decode()

    assert response.status_code == 200
    assert html.startswith("<!DOCTYPE html>")
    assert '<html lang="fr">' in html
    assert "<title>About | Example</title>" in html
    assert '<meta name="description" content="All about us.">' in html
    assert '<link rel="canonical" href="http://testserver/about/">' in html
    assert "Hello" in html
    assert 'name="robots"' not in html


@pytest.mark.django_db
def test_language_defaults_to_language_code_and_noindex_is_announced(
    site: Site,
) -> None:
    _publish(site, "/hidden/", noindex=True)

    html = Client().get("/hidden/").content.decode()

    assert '<html lang="en">' in html
    assert '<meta name="robots" content="noindex">' in html


@pytest.mark.django_db
def test_titles_and_descriptions_are_escaped(site: Site) -> None:
    _publish(site, "/x/", title="<b>Bold</b>", description='"quoted"')

    html = Client().get("/x/").content.decode()

    assert "&lt;b&gt;Bold&lt;/b&gt;" in html
    assert "&quot;quoted&quot;" in html


@pytest.mark.django_db
def test_unknown_paths_are_404(site: Site) -> None:
    assert Client().get("/nothing-here/").status_code == 404


@pytest.mark.django_db
def test_drafts_are_not_served(site: Site) -> None:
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

    assert Client().get("/draft/").status_code == 404


@pytest.mark.django_db
def test_a_missing_trailing_slash_is_redirected(site: Site) -> None:
    _publish(site, "/about/")

    response = Client().get("/about?x=1")

    assert response.status_code == 301
    assert response["Location"] == "/about/?x=1"
    assert response["Cache-Control"] == "max-age=3600"


@pytest.mark.django_db
def test_post_is_not_allowed(site: Site) -> None:
    _publish(site, "/about/")

    assert Client().post("/about/").status_code == 405


# --- Path parameters ----------------------------------------------------------------


def _detail_page(site: Site, *, required: bool) -> None:
    """/sites/<slug>/ shows the site whose domain is <slug>.example.com."""
    from django.apps import apps

    registry = apps.get_app_config("mcms_data").data_registry
    if "test-sites" not in registry:
        registry.register(
            "test-sites", Site, fields=["name", "domain"], lookup_fields=["domain"]
        )
    node = RenderNode(
        component_id="paragraph",
        values={"content": "Site: --item.name-- (--url.slug--)"},
        data_context=DataContext(
            type=DataContextType.INTERNAL,
            source="test-sites",
            context="item",
            query={
                "lookup": {"field": "domain", "value": "--url.slug--.example.com"},
                "required": required,
            },
        ),
    )
    _publish(site, "/sites/<slug>/", node, identifier="site-detail")


@pytest.mark.django_db
def test_path_parameters_feed_the_page_data(site: Site) -> None:
    Site.objects.create(domain="blue.example.com", name="Blue")
    _detail_page(site, required=True)

    response = Client().get("/sites/blue/")

    assert response.status_code == 200
    assert "Site: Blue (blue)" in response.content.decode()


@pytest.mark.django_db
def test_a_required_record_that_is_missing_is_404(site: Site) -> None:
    _detail_page(site, required=True)

    assert Client().get("/sites/none/").status_code == 404


@pytest.mark.django_db
def test_an_optional_record_that_is_missing_renders_nothing(site: Site) -> None:
    _detail_page(site, required=False)

    response = Client().get("/sites/none/")

    assert response.status_code == 200
    assert "Site:" not in response.content.decode()


@pytest.mark.django_db
def test_exact_paths_win_over_patterns(site: Site) -> None:
    _detail_page(site, required=False)
    _publish(site, "/sites/all/", _text("All sites"), identifier="all-sites")

    assert "All sites" in Client().get("/sites/all/").content.decode()


# --- Redirects ------------------------------------------------------------------------


@pytest.mark.django_db
def test_changing_a_path_redirects_the_old_one(site: Site) -> None:
    page = _publish(site, "/old/")
    model = PageModel.objects.get(pk=page.id)
    model.path = "/new/"
    model.save()

    response = Client().get("/old/")

    assert response.status_code == 301
    assert response["Location"] == "/new/"
    # Browsers re-check after an hour, so a deleted redirect stops (C55).
    assert response["Cache-Control"] == "max-age=3600"


@pytest.mark.django_db
def test_a_deleted_redirect_stops_at_once(site: Site) -> None:
    RedirectModel.objects.create(site=site, old_path="/gone/", new_path="/shop/")
    assert Client().get("/gone/").status_code == 301

    RedirectModel.objects.filter(old_path="/gone/").delete()

    assert Client().get("/gone/").status_code == 404


@pytest.mark.django_db
def test_moving_twice_does_not_chain_and_moving_back_removes_the_loop(
    site: Site,
) -> None:
    page = _publish(site, "/a/")
    model = PageModel.objects.get(pk=page.id)
    for path in ("/b/", "/c/"):
        model.path = path
        model.save()

    assert RedirectModel.objects.get(old_path="/a/").new_path == "/c/"
    assert RedirectModel.objects.get(old_path="/b/").new_path == "/c/"

    model.path = "/a/"
    model.save()

    assert not RedirectModel.objects.filter(old_path="/a/").exists()
    assert Client().get("/a/").status_code == 200


@pytest.mark.django_db
def test_temporary_redirects(site: Site) -> None:
    RedirectModel.objects.create(
        site=site, old_path="/sale/", new_path="/shop/", permanent=False
    )

    response = Client().get("/sale/")

    assert response.status_code == 302


# --- Sitemap and robots ------------------------------------------------------------------


@pytest.mark.django_db
def test_sitemap_lists_indexable_published_pages(site: Site) -> None:
    _publish(site, "/about/")
    _publish(site, "/hidden/", noindex=True)
    _detail_page(site, required=False)

    response = Client().get("/sitemap.xml")
    xml = response.content.decode()

    assert response.status_code == 200
    assert response["Content-Type"].startswith("application/xml")
    assert "<loc>http://testserver/about/</loc>" in xml
    assert "/hidden/" not in xml
    assert "&lt;slug&gt;" not in xml and "<slug>" not in xml


@pytest.mark.django_db
def test_robots_points_to_the_sitemap(site: Site) -> None:
    text = Client().get("/robots.txt").content.decode()

    assert "Sitemap: http://testserver/sitemap.xml" in text
