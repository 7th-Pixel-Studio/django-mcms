"""
The page, layout and theme endpoints with a database (M2).

* A rejected operation saves nothing (review items R5 and R6).
* Missing content is 404, bad input 400/422, all as the JSON envelope.
* A page with a broken component still opens in the editor, which shows a
  placeholder for that component.
"""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.test import Client
from django.urls import reverse

from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.renderer import ERROR_PLACEHOLDER_CLASS
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime, reset_runtime
from mcms.sites.models import SiteSettings

User = get_user_model()


@pytest.fixture
def site(db: None) -> Site:
    reset_runtime()
    return Site.objects.get(id=1)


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


def _store(site: Site, *children: RenderNode) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    for child in children:
        tree.add_child(tree.root_id, child)
    page, _model = PageRepository().create(
        Page(
            identifier="about",
            title="About",
            slug="about",
            path="/about/",
            render_tree=tree,
            site_id=site.id,
        )
    )
    return page


def _stored_tree(page: Page) -> RenderTree:
    return PageRepository().get_by_id(page_id=page.id, status=None).render_tree


def _post(
    editor_client: Client, page_id: object, body: Any
) -> tuple[int, dict[str, Any]]:
    response = editor_client.post(
        reverse("mcms_editor:tree-operation", args=[str(page_id)]),
        data=body if isinstance(body, str) else json.dumps(body),
        content_type="application/json",
    )
    return response.status_code, json.loads(response.content)


@pytest.mark.django_db
def test_add_child_saves_and_returns_the_new_state(
    editor_client: Client, site: Site
) -> None:
    page = _store(site)

    status, data = _post(
        editor_client,
        page.id,
        {
            "operation": "add_child",
            "componentId": "paragraph",
            "parentId": str(page.render_tree.root_id),
        },
    )

    assert status == 200
    assert data["ok"] is True
    assert len(data["nodes"]) == 2
    assert data["events"][-1]["code"] == "editor.operation_succeeded"
    assert len(_stored_tree(page).get_children(page.render_tree.root_id)) == 1


@pytest.mark.django_db
def test_an_invalid_update_saves_nothing(editor_client: Client, site: Site) -> None:
    child = RenderNode(component_id="paragraph", values={"content": "Original"})
    page = _store(site, child)

    status, data = _post(
        editor_client,
        page.id,
        {
            "operation": "update_node",
            "nodeId": str(child.id),
            "nodeValues": {"content": "Changed", "no_such_field": 1},
        },
    )

    assert status == 422
    assert data["ok"] is False
    assert data["code"] == "editor.operation_invalid"
    assert data["events"][-1]["node_id"] == str(child.id)
    assert _stored_tree(page).get_node(child.id).values["content"] == "Original"


@pytest.mark.django_db
def test_an_unknown_operation_saves_nothing(editor_client: Client, site: Site) -> None:
    page = _store(site)

    status, data = _post(editor_client, page.id, {"operation": "explode"})

    assert status == 422
    assert data["code"] == "editor.operation_invalid"


@pytest.mark.django_db
@pytest.mark.parametrize("page_id", [uuid4(), "not-a-uuid"])
def test_unknown_pages_are_404(editor_client: Client, page_id: object) -> None:
    status, data = _post(editor_client, page_id, {"operation": "save"})

    assert status == 404
    assert data["code"] == "editor.not_found"


@pytest.mark.django_db
def test_a_body_that_is_not_json_is_400(editor_client: Client, site: Site) -> None:
    page = _store(site)

    status, data = _post(editor_client, page.id, "{not json")

    assert status == 400
    assert data["code"] == "editor.request_invalid"


@pytest.mark.django_db
def test_a_layout_of_no_site_is_refused(editor_client: Client, site: Site) -> None:
    page = _store(site)

    status, data = _post(
        editor_client, page.id, {"operation": "save", "layout": "nope"}
    )

    assert status == 422
    assert "nope" in data["error"]


@pytest.mark.django_db
def test_a_broken_component_shows_as_a_placeholder(
    editor_client: Client, site: Site
) -> None:
    broken = RenderNode(component_id="uninstalled-plugin-component")
    page = _store(site, broken, RenderNode("paragraph", {"content": "Still here"}))

    status, data = _post(editor_client, page.id, {"operation": "save"})
    editor_page = editor_client.get(
        reverse("mcms_editor:page_edit", args=[str(page.id)])
    )

    assert status == 200
    assert ERROR_PLACEHOLDER_CLASS in data["html"]
    assert f'data-node-id="{broken.id}"' in data["html"]
    assert "Still here" in data["html"]
    assert [event["code"] for event in data["events"]].count(
        "render.component_unknown"
    ) == 1
    assert editor_page.status_code == 200


@pytest.mark.django_db
def test_editor_pages_for_unknown_content_are_404(editor_client: Client) -> None:
    response = editor_client.get(reverse("mcms_editor:page_edit", args=[str(uuid4())]))

    assert response.status_code == 404


# --- Themes -------------------------------------------------------------------------


def _theme_post(
    editor_client: Client, theme_id: object, body: Any
) -> tuple[int, dict[str, Any]]:
    response = editor_client.post(
        reverse("mcms_editor:theme-operation", args=[str(theme_id)]),
        data=json.dumps(body),
        content_type="application/json",
    )
    return response.status_code, json.loads(response.content)


@pytest.mark.django_db
def test_unknown_themes_are_404(editor_client: Client) -> None:
    status, data = _theme_post(editor_client, uuid4(), {"section": "save", "theme": {}})

    assert status == 404
    assert data["code"] == "editor.not_found"


@pytest.mark.django_db
def test_theme_save_returns_the_theme_and_its_css(editor_client: Client) -> None:
    runtime = get_runtime()
    theme, _model = runtime.theme_repository.create(runtime.default_theme)
    exported = runtime.design_manager.exporter.export_dict(theme)

    status, data = _theme_post(
        editor_client, theme.id, {"section": "save", "theme": exported}
    )

    assert status == 200
    assert data["ok"] is True
    assert data["theme"]["metadata"]["identifier"] == theme.identifier
    assert isinstance(data["css"], str)


@pytest.mark.django_db
def test_unknown_theme_sections_are_422(editor_client: Client) -> None:
    runtime = get_runtime()
    theme, _model = runtime.theme_repository.create(runtime.default_theme)

    status, data = _theme_post(
        editor_client, theme.id, {"section": "drop", "theme": {}}
    )

    assert status == 422
