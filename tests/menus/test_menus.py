"""
Menus (M12c) with a database: page links follow their page (path, title,
access, publication), the admin checks the links, and pages show the menu
with the current page marked.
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

from mcms.core.access import AccessRule, Audience, PageAccess
from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.menus.lookup import SiteMenus
from mcms.menus.models.menu import MenuModel
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime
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
def admin_client(site: Site) -> Client:
    user: Any = User.objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


def _page(
    site: Site,
    path: str,
    title: str,
    *,
    publish: bool = True,
    menu: str = "",
    **fields: Any,
) -> Page:
    tree = RenderTree(root=RenderNode("container"))
    if menu:
        tree.add_child(
            tree.root_id, RenderNode("menu", {"menu": menu, "label": "Main menu"})
        )
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": f"{title} text"}))
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier=path.strip("/").replace("/", "-") or "home",
            title=title,
            slug="page",
            path=path,
            render_tree=tree,
            site_id=site.id,
            **fields,
        )
    )
    if publish:
        repository.publish(page.id)
    return page


def _menu(
    site: Site, items: list[dict[str, Any]], identifier: str = "main"
) -> MenuModel:
    return MenuModel.objects.create(
        site=site, identifier=identifier, name=identifier.title(), items=items
    )


def test_page_links_take_the_page_s_path_and_title(site: Site) -> None:
    about = _page(site, "/about/", "About us")
    _menu(
        site,
        [
            {"label": "", "page": str(about.id), "url": ""},
            {"label": "Shop", "url": "https://shop.example/"},
        ],
    )

    links = SiteMenus(site.id).menu("main")

    assert links is not None
    assert [(link.label, link.url) for link in links] == [
        ("About us", "/about/"),
        ("Shop", "https://shop.example/"),
    ]
    assert SiteMenus(site.id).menu("footer") is None


def test_links_to_unpublished_or_deleted_pages_are_left_out(site: Site) -> None:
    draft = _page(site, "/draft/", "Draft", publish=False)
    gone = _page(site, "/gone/", "Gone")
    _menu(
        site,
        [
            {"label": "", "page": str(draft.id), "url": ""},
            {
                "label": "Gone",
                "page": str(gone.id),
                "url": "",
                "children": [{"label": "Inside", "url": "/x/"}],
            },
            {"label": "Kept", "url": "/kept/"},
        ],
    )
    PageModel.objects.filter(pk=gone.id).delete()

    links = SiteMenus(site.id).menu("main")

    assert links is not None and [link.label for link in links] == ["Kept"]


def test_a_page_s_access_rule_comes_with_its_link(site: Site) -> None:
    members = _page(
        site,
        "/members/",
        "Members",
        access=PageAccess(rule=AccessRule(Audience.SIGNED_IN)),
    )
    _menu(site, [{"label": "", "page": str(members.id), "url": ""}])

    links = SiteMenus(site.id).menu("main")

    assert links is not None and links[0].rule is not None


def test_a_page_shows_its_menu_with_the_current_page_marked(site: Site) -> None:
    home = _page(site, "/", "Home", publish=False)
    about = _page(site, "/about/", "About", menu="main")
    _menu(
        site,
        [
            {"label": "", "page": str(home.id), "url": ""},
            {
                "label": "",
                "page": str(about.id),
                "url": "",
                "children": [{"label": "Team", "url": "/about/team/"}],
            },
        ],
    )
    PageRepository().publish(home.id)

    html = Client().get("/about/").content.decode()

    assert 'aria-label="Main menu"' in html
    assert '<a class="menu__link" href="/about/" aria-current="page">About</a>' in html
    assert '<a class="menu__link" href="/">Home</a>' in html
    assert "Team" in html
    assert "mcms_menu_runtime.js" in html  # the bundled plugin makes the buttons work
    assert ".menu__list" in html  # the theme's CSS has the menu rules


def test_the_admin_creates_a_menu_then_edits_its_links(
    admin_client: Client, site: Site
) -> None:
    about = _page(site, "/about/", "About")
    response = admin_client.post(
        reverse("admin:mcms_menus_menumodel_add"),
        {"site": site.id, "name": "Main", "identifier": "main"},
    )
    assert response.status_code == 302
    menu = MenuModel.objects.get()
    url = reverse("admin:mcms_menus_menumodel_change", args=[menu.pk])

    page = admin_client.get(url).content.decode()
    assert "mcms_menus/menu_editor.js" in page
    assert f'"id": "{about.id}"' in page  # the pages offered to page links

    items = [
        {"label": "", "page": str(about.id)},
        {"label": "Blog", "url": "https://blog.example/"},
    ]
    response = admin_client.post(url, {"name": "Main menu", "items": json.dumps(items)})

    assert response.status_code == 302
    menu.refresh_from_db()
    assert menu.name == "Main menu"
    assert [item["label"] or item["page"] for item in menu.items] == [
        str(about.id),
        "Blog",
    ]


@pytest.mark.parametrize(
    ("items", "message"),
    [
        ([{"label": "Bad", "url": "javascript:alert(1)"}], "not allowed"),
        (
            [{"label": "", "page": "00000000-0000-0000-0000-000000000000"}],
            "not on this site",
        ),
        ("not json", "valid JSON"),
    ],
)
def test_the_admin_refuses_links_that_are_not_valid(
    admin_client: Client, site: Site, items: Any, message: str
) -> None:
    menu = _menu(site, [])
    url = reverse("admin:mcms_menus_menumodel_change", args=[menu.pk])

    response = admin_client.post(
        url,
        {
            "name": "Main",
            "items": items if isinstance(items, str) else json.dumps(items),
        },
    )

    assert response.status_code == 200
    assert message in response.content.decode()
    menu.refresh_from_db()
    assert menu.items == []


def test_the_page_editor_lists_the_site_s_menus(site: Site) -> None:
    user: Any = User.objects.create_user(username="editor", password="x", is_staff=True)
    user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
    settings_row, _created = SiteSettings.objects.get_or_create(site=site)
    settings_row.editors.add(user)
    client = Client()
    client.force_login(user)
    menu = _menu(site, [])
    page = _page(site, "/about/", "About")

    response = client.get(reverse("mcms_editor:page_edit", args=[page.id]))

    assert response.context["menus"] == [
        {
            "identifier": "main",
            "name": "Main",
            "edit_url": reverse("admin:mcms_menus_menumodel_change", args=[menu.pk]),
        }
    ]
