"""
The page editor's canvas shows the page inside its layout (review item C56).

Before, choosing a layout only stored its name for the next save; the canvas
always showed the page alone. Now saving with a layout returns the page
rendered inside it, the editor page opens that way, and the layout editor has
no layout selector or Publish button.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.test import Client
from django.urls import reverse

from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.layouts.layout import CONTENT_MARKER, MCMSLayout
from mcms.layouts.repository import LayoutRepository
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime, reset_runtime
from mcms.sites.models import SiteSettings

User = get_user_model()

#: Text only the layout contains.
FOOTER = "Layout footer text"


@pytest.fixture
def site(db: None) -> Site:
    reset_runtime()
    return Site.objects.get(id=1)


@pytest.fixture
def editor_client(site: Site) -> Client:
    user: Any = User.objects.create_user(username="editor", password="x", is_staff=True)
    user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
    settings_row, _created = SiteSettings.objects.get_or_create(site=site)
    settings_row.editors.add(user)
    client = Client()
    client.force_login(user)
    return client


def _layout(site: Site, *, with_content_node: bool = True) -> Any:
    tree = RenderTree(root=RenderNode(component_id="container"))
    if with_content_node:
        tree.add_child(tree.root_id, RenderNode("primary", {CONTENT_MARKER: True}))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": FOOTER}))
    if not with_content_node:
        # Stored as before content nodes were required (the manager refuses it).
        return LayoutRepository().create(
            MCMSLayout(
                name="Main", identifier="main", render_tree=tree, site_id=site.id
            )
        )
    return get_runtime().layout_manager.create_new(
        name="Main", identifier="main", render_tree=tree, site_id=site.id
    )


def _page(site: Site, layout: str | None = None) -> Page:
    tree = RenderTree(root=RenderNode(component_id="container"))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": "Page text"}))
    page, _model = PageRepository().create(
        Page(
            identifier="about",
            title="About",
            slug="about",
            path="/about/",
            render_tree=tree,
            site_id=site.id,
            layout=layout,
        )
    )
    return page


def _save(client: Client, page: Page, layout: str | None) -> dict[str, Any]:
    response = client.post(
        reverse("mcms_editor:tree-operation", args=[str(page.id)]),
        data=json.dumps({"operation": "save", "layout": layout}),
        content_type="application/json",
    )
    assert response.status_code == 200
    data: dict[str, Any] = json.loads(response.content)
    return data


@pytest.mark.django_db
def test_saving_with_a_layout_shows_the_page_inside_it(
    editor_client: Client, site: Site
) -> None:
    _layout(site)
    page = _page(site)

    data = _save(editor_client, page, "main")

    assert data["selected_layout"] == "main"
    assert FOOTER in data["html"]
    assert "Page text" in data["html"]
    # The page's own nodes keep their ids, so the editor still finds them.
    for node_id in data["nodes"]:
        assert f'id="{node_id}"' in data["html"]


@pytest.mark.django_db
def test_choosing_none_shows_the_page_alone(editor_client: Client, site: Site) -> None:
    _layout(site)
    page = _page(site, layout="main")

    data = _save(editor_client, page, None)

    assert data["selected_layout"] is None
    assert FOOTER not in data["html"]
    assert "Page text" in data["html"]


@pytest.mark.django_db
def test_the_editor_opens_with_the_page_inside_its_layout(
    editor_client: Client, site: Site
) -> None:
    _layout(site)
    page = _page(site, layout="main")

    html = editor_client.get(
        reverse("mcms_editor:page_edit", args=[str(page.id)])
    ).content.decode()

    assert FOOTER in html
    assert 'id="layout-selector"' in html
    assert 'id="action-publish"' in html


@pytest.mark.django_db
def test_a_layout_without_a_content_node_shows_the_page_alone_with_a_warning(
    editor_client: Client, site: Site
) -> None:
    _layout(site, with_content_node=False)
    page = _page(site)

    data = _save(editor_client, page, "main")

    assert FOOTER not in data["html"]
    assert "Page text" in data["html"]
    assert "editor.layout_unusable" in [event["code"] for event in data["events"]]


@pytest.mark.django_db
def test_the_layout_editor_has_no_layout_selector_or_publish(
    editor_client: Client, site: Site
) -> None:
    layout = _layout(site)

    html = editor_client.get(
        reverse("mcms_editor:layout_edit", args=[str(layout.id)])
    ).content.decode()

    assert 'id="layout-selector"' not in html
    assert 'id="action-publish"' not in html
    assert 'id="action-save"' in html


def _layout_operation(
    client: Client, layout: Any, body: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    response = client.post(
        reverse("mcms_editor:layout-operation", args=[str(layout.id)]),
        data=json.dumps(body),
        content_type="application/json",
    )
    data: dict[str, Any] = json.loads(response.content)
    return response.status_code, data


@pytest.mark.django_db
def test_a_layout_cannot_lose_its_content_node(
    editor_client: Client, site: Site
) -> None:
    layout = _layout(site)
    content = layout.content_node

    status, data = _layout_operation(
        editor_client, layout, {"operation": "remove", "nodeId": content}
    )

    assert status == 422
    assert "page content node" in data["error"]
    stored = get_runtime().get_layout("main", site.id)
    assert stored is not None and stored.content_node == content


@pytest.mark.django_db
def test_the_layout_content_template_gives_a_layout_its_content_node(
    editor_client: Client, site: Site
) -> None:
    layout = _layout(site, with_content_node=False)

    status, _data = _layout_operation(
        editor_client,
        layout,
        {
            "operation": "add_template",
            "parentId": str(layout.render_tree.root_id),
            "template": "layout-content",
        },
    )

    assert status == 200
    stored = get_runtime().get_layout("main", site.id)
    assert stored is not None and stored.content_node is not None


@pytest.mark.django_db
def test_the_page_editor_does_not_offer_layout_templates(
    editor_client: Client, site: Site
) -> None:
    layout = _layout(site)
    page = _page(site)

    page_html = editor_client.get(
        reverse("mcms_editor:page_edit", args=[str(page.id)])
    ).content.decode()
    layout_html = editor_client.get(
        reverse("mcms_editor:layout_edit", args=[str(layout.id)])
    ).content.decode()

    assert "Layout Data Content" not in page_html
    assert "Layout Data Content" in layout_html


@pytest.mark.django_db
def test_a_broken_layout_never_stops_the_public_page(site: Site) -> None:
    _layout(site, with_content_node=False)
    page = _page(site, layout="main")
    PageRepository().publish(page.id)

    response = Client().get("/about/")

    assert response.status_code == 200
    html = response.content.decode()
    assert "Page text" in html
    assert FOOTER not in html
