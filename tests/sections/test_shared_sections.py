"""
Shared sections (M12b): stored per site with a draft and a published
version, shown on every page and layout that places them, edited in the
MCMS editor, copied into a page on request, never nested, and never deleted
while in use.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.test import Client
from django.urls import reverse

from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.pages.models.pages import PageVersionModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime
from mcms.sections.exceptions import SectionError
from mcms.sections.lookup import SiteSections
from mcms.sections.models.section import SharedSectionModel
from mcms.sections.repository import SectionRepository
from mcms.sections.section import SharedSection
from mcms.sections.usages import section_usages
from mcms.sites.models import SiteSettings

User = get_user_model()


@pytest.fixture
def site(db: None) -> Site:
    reset_runtime()
    site = Site.objects.get(id=1)
    site.domain, site.name = "testserver", "Example"
    site.save()
    return site


@pytest.fixture
def other_site(db: None) -> Site:
    return Site.objects.create(domain="other.example", name="Other")


@pytest.fixture
def editor_client(site: Site) -> Client:
    """A client logged in as an editor of ``site``."""
    user: Any = User.objects.create_user(username="editor", password="x", is_staff=True)
    user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
    settings_row, _created = SiteSettings.objects.get_or_create(site=site)
    settings_row.editors.add(user)
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def admin_client(site: Site) -> Client:
    user: Any = User.objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


def _tree(*children: RenderNode) -> RenderTree:
    tree = RenderTree(root=RenderNode("container"))
    for child in children:
        tree.add_child(tree.root_id, child)
    return tree


def _section(
    site: Site, identifier: str = "newsletter", *texts: str, publish: bool = True
) -> SharedSection:
    repository = SectionRepository()
    section = repository.create(
        site_id=site.id,
        identifier=identifier,
        name=identifier.title(),
        tree=_tree(*(RenderNode("paragraph", {"content": text}) for text in texts)),
    )
    return repository.publish(section.id) if publish else section


def _page(
    site: Site, path: str = "/about/", *, publish: bool = True, **values: Any
) -> Page:
    children = [RenderNode("heading", {"content": "Page heading", "level": 2})]
    if values:
        children.append(RenderNode("shared_section", values))
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=path.strip("/") or "home",
            title=path.strip("/").title() or "Home",
            slug="page",
            path=path,
            render_tree=_tree(*children),
            site_id=site.id,
        )
    )
    if publish:
        repository.publish(page.id, sections=SiteSections(site.id))
    return page


def _post(client: Client, name: str, object_id: object, body: Any) -> tuple[int, Any]:
    response = client.post(
        reverse(f"mcms_editor:{name}", args=[str(object_id)]),
        data=json.dumps(body),
        content_type="application/json",
    )
    return response.status_code, json.loads(response.content)


# --- Stored sections ------------------------------------------------------------


def test_a_new_section_is_an_unpublished_empty_container(site: Site) -> None:
    repository = SectionRepository()

    section = repository.create(
        site_id=site.id, identifier="cta", name="Call to action"
    )

    assert section.published_tree is None
    assert section.draft_tree.root.component_id == "container"
    assert repository.has_unpublished_changes(section)
    assert SiteSections(site.id).section_tree("cta") is None


def test_an_identifier_is_unique_per_site(site: Site, other_site: Site) -> None:
    repository = SectionRepository()
    repository.create(site_id=site.id, identifier="cta", name="A")

    with pytest.raises(SectionError):
        repository.create(site_id=site.id, identifier="cta", name="B")
    assert repository.create(site_id=other_site.id, identifier="cta", name="C")


def test_publishing_makes_the_draft_what_pages_show(site: Site) -> None:
    repository = SectionRepository()
    section = _section(site, "cta", "First")
    section.draft_tree = _tree(RenderNode("paragraph", {"content": "Second"}))
    repository.save_draft(section)

    assert repository.has_unpublished_changes(repository.get_by_id(section.id))
    shown = SiteSections(site.id).section_tree("cta")
    assert shown is not None
    assert "First" in RenderTreeSerializer().to_json(shown)

    repository.publish(section.id)

    assert not repository.has_unpublished_changes(repository.get_by_id(section.id))
    shown = SiteSections(site.id).section_tree("cta")
    assert shown is not None
    assert "Second" in RenderTreeSerializer().to_json(shown)


def test_a_site_sees_only_its_own_sections(site: Site, other_site: Site) -> None:
    _section(other_site, "cta", "Elsewhere")

    assert SiteSections(site.id).section_tree("cta") is None
    assert SiteSections(other_site.id).section_tree("cta") is not None


# --- On pages -------------------------------------------------------------------


def test_a_published_page_shows_the_section(site: Site) -> None:
    _section(site, "newsletter", "Join our newsletter")
    _page(site, "/about/", section="newsletter")

    html = Client().get("/about/").content.decode()

    assert "Page heading" in html
    assert "Join our newsletter" in html


def test_publishing_a_section_changes_every_page_at_once(site: Site) -> None:
    section = _section(site, "newsletter", "Old text")
    _page(site, "/about/", section="newsletter")
    _page(site, "/contact/", section="newsletter")
    repository = SectionRepository()
    section.draft_tree = _tree(RenderNode("paragraph", {"content": "New text"}))
    repository.save_draft(section)

    assert "Old text" in Client().get("/contact/").content.decode()

    repository.publish(section.id)

    for path in ("/about/", "/contact/"):
        html = Client().get(path).content.decode()
        assert "New text" in html and "Old text" not in html


def test_an_unpublished_section_shows_nothing_to_visitors(site: Site) -> None:
    _section(site, "draft", "Not yet", publish=False)
    _page(site, "/about/", section="draft")

    response = Client().get("/about/")

    assert response.status_code == 200
    assert "Not yet" not in response.content.decode()


def test_a_layout_can_place_a_section(site: Site) -> None:
    _section(site, "strip", "Site-wide strip")
    manager: Any = apps.get_app_config("mcms_layouts").layout_manager
    layout = manager.create_new(name="Main", identifier="main", site_id=site.id)
    layout.render_tree.add_child(
        layout.render_tree.root_id, RenderNode("shared_section", {"section": "strip"})
    )
    manager.update(layout)
    page = _page(site, "/about/", publish=False)
    page.layout = "main"
    repository = PageRepository()
    repository.update_version(page)
    repository.publish(page.id)

    html = Client().get("/about/").content.decode()

    assert "Site-wide strip" in html and "Page heading" in html


def test_page_search_includes_the_section_text(site: Site) -> None:
    section = _section(site, "newsletter", "Giraffes newsletter")
    _page(site, "/about/", section="newsletter")

    stored = PageVersionModel.objects.get(status="published")
    assert "Giraffes newsletter" in stored.search_text

    repository = SectionRepository()
    section.draft_tree = _tree(
        RenderNode("paragraph", {"content": "Zebras newsletter"})
    )
    repository.save_draft(section)
    repository.publish(section.id)

    stored.refresh_from_db()
    assert "Zebras newsletter" in stored.search_text
    assert "Giraffes" not in stored.search_text


# --- Where they are used --------------------------------------------------------


def test_usages_are_the_pages_and_layouts_that_place_a_section(site: Site) -> None:
    _section(site, "cta", "Call")
    _page(site, "/about/", section="cta")
    _page(site, "/other/", section="something-else")
    _page(site, "/draft/", publish=False, section="cta")
    manager: Any = apps.get_app_config("mcms_layouts").layout_manager
    layout = manager.create_new(name="Main", identifier="main", site_id=site.id)
    layout.render_tree.add_child(
        layout.render_tree.root_id, RenderNode("shared_section", {"section": "cta"})
    )
    manager.update(layout)

    labels = [usage.label for usage in section_usages(site.id, "cta")]

    assert labels == [
        'Layout "Main"',
        'Page "About" (/about/)',
        'Page "Draft" (/draft/)',
    ]
    assert section_usages(site.id, "unused") == []


# --- Admin ----------------------------------------------------------------------


def test_the_admin_creates_an_unpublished_section(
    admin_client: Client, site: Site
) -> None:
    response = admin_client.post(
        reverse("admin:mcms_sections_sharedsectionmodel_add"),
        {"site": site.id, "name": "Newsletter", "identifier": "newsletter"},
    )

    assert response.status_code == 302
    model = SharedSectionModel.objects.get()
    assert (model.identifier, model.published_tree) == ("newsletter", None)


def test_the_admin_refuses_identifiers_that_are_not_allowed(
    admin_client: Client, site: Site
) -> None:
    response = admin_client.post(
        reverse("admin:mcms_sections_sharedsectionmodel_add"),
        {"site": site.id, "name": "Bad", "identifier": "Not Allowed"},
    )

    assert response.status_code == 200
    assert not SharedSectionModel.objects.exists()


def test_a_section_in_use_cannot_be_deleted(admin_client: Client, site: Site) -> None:
    section = _section(site, "cta", "Call")
    _page(site, "/about/", section="cta")
    url = reverse("admin:mcms_sections_sharedsectionmodel_delete", args=[section.id])

    page = admin_client.get(url).content.decode()
    admin_client.post(url, {"post": "yes"})

    # Django shows the protected objects, quotes escaped, and no delete button.
    assert "Cannot delete" in page
    assert "Page &quot;About&quot; (/about/)" in page
    assert SharedSectionModel.objects.filter(pk=section.id).exists()


def test_an_unused_section_can_be_deleted(admin_client: Client, site: Site) -> None:
    section = _section(site, "cta", "Call")
    url = reverse("admin:mcms_sections_sharedsectionmodel_delete", args=[section.id])

    admin_client.post(url, {"post": "yes"})

    assert not SharedSectionModel.objects.exists()


# --- Editor ---------------------------------------------------------------------


def test_the_section_editor_opens_without_the_shared_section_element(
    editor_client: Client, site: Site
) -> None:
    section = _section(site, "cta", "Call", publish=False)

    response = editor_client.get(reverse("mcms_editor:section_edit", args=[section.id]))

    assert response.status_code == 200
    components = response.context["components"]
    assert "paragraph" in components and "shared_section" not in components
    assert response.context["sections"] == []
    assert response.context["published"] is False


def test_the_page_editor_lists_the_site_s_sections(
    editor_client: Client, site: Site
) -> None:
    _section(site, "cta", "Call")
    page = _page(site, "/about/")

    response = editor_client.get(reverse("mcms_editor:page_edit", args=[page.id]))

    sections = response.context["sections"]
    assert [(item["identifier"], item["published"]) for item in sections] == [
        ("cta", True)
    ]
    assert sections[0]["edit_url"].endswith(
        f"/sections/{_stored_id(site, 'cta')}/edit/"
    )


def _stored_id(site: Site, identifier: str) -> str:
    return str(SharedSectionModel.objects.get(site=site, identifier=identifier).pk)


def test_editing_and_publishing_a_section_in_the_editor(
    editor_client: Client, site: Site
) -> None:
    section = _section(site, "cta", publish=False)

    status, data = _post(
        editor_client,
        "section-operation",
        section.id,
        {
            "operation": "add_child",
            "parentId": str(section.draft_tree.root_id),
            "componentId": "paragraph",
        },
    )
    assert status == 200 and data["published"] is False

    status, data = _post(
        editor_client, "section-operation", section.id, {"operation": "publish"}
    )

    assert status == 200 and data["published"] is True
    assert SiteSections(site.id).section_tree("cta") is not None


def test_a_section_cannot_hold_another(editor_client: Client, site: Site) -> None:
    section = _section(site, "cta", publish=False)

    status, data = _post(
        editor_client,
        "section-operation",
        section.id,
        {
            "operation": "add_child",
            "parentId": str(section.draft_tree.root_id),
            "componentId": "shared_section",
        },
    )

    assert status == 422
    assert "cannot hold another" in data["error"]
    stored = SectionRepository().get_by_id(section.id)
    assert len(stored.draft_tree.subtree_ids(stored.draft_tree.root_id)) == 1


def test_make_it_part_of_this_page(editor_client: Client, site: Site) -> None:
    _section(site, "cta", "Copied text")
    page = _page(site, "/about/", publish=False, section="cta")
    tree = PageRepository().get_by_id(page_id=page.id, status=None).render_tree
    placed = next(
        node_id
        for node_id in tree.subtree_ids(tree.root_id)
        if tree.get_node(node_id).component_id == "shared_section"
    )

    status, data = _post(
        editor_client,
        "tree-operation",
        page.id,
        {"operation": "detach_section", "nodeId": str(placed)},
    )

    assert status == 200
    tree = PageRepository().get_by_id(page_id=page.id, status=None).render_tree
    components = [
        tree.get_node(node_id).component_id
        for node_id in tree.subtree_ids(tree.root_id)
    ]
    assert "shared_section" not in components
    assert components.count("container") == 2  # the page's and the copied section's
    assert "Copied text" in RenderTreeSerializer().to_json(tree)
    assert data["created_node"] is not None


def test_an_unpublished_section_cannot_be_copied(
    editor_client: Client, site: Site
) -> None:
    _section(site, "cta", "Draft", publish=False)
    page = _page(site, "/about/", publish=False, section="cta")
    tree = PageRepository().get_by_id(page_id=page.id, status=None).render_tree
    placed = tree.children_mapping[tree.root_id][-1]

    status, data = _post(
        editor_client,
        "tree-operation",
        page.id,
        {"operation": "detach_section", "nodeId": str(placed)},
    )

    assert status == 422
    assert "not published" in data["error"]


def test_an_editor_of_another_site_cannot_edit_the_section(
    editor_client: Client, other_site: Site
) -> None:
    section = _section(other_site, "cta", "Elsewhere", publish=False)

    status, _data = _post(
        editor_client, "section-operation", section.id, {"operation": "save"}
    )
    response = editor_client.get(reverse("mcms_editor:section_edit", args=[section.id]))

    assert status == 403
    assert response.status_code == 403
