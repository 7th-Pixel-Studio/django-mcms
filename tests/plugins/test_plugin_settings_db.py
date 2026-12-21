"""
Plugin settings with a database (M13a): values per site, the superusers'
admin form, and the values on pages (data, JSON for scripts, CSS variables).
"""

from __future__ import annotations

from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.sites.models import Site
from django.test import Client
from django.urls import reverse

from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.plugins.models.settings import PluginSettingsModel
from mcms.plugins.plugin import MCMSPlugin
from mcms.plugins.setting_fields import parse_settings
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import reset_runtime

User = get_user_model()

PLUGIN = MCMSPlugin(
    identifier="cookie_consent",
    name="Cookie consent",
    version="1.0.0",
    author="7th Pixel Studio",
    description="Asks before setting cookies.",
    settings=parse_settings(
        {
            "message": {"type": "long_text", "default": "We use cookies."},
            "background": {"type": "color", "default": "#111827"},
            "days": {"type": "integer", "default": 180, "minimum": 1, "maximum": 3650},
            "position": {
                "type": "choice",
                "default": "bottom",
                "choices": [
                    {"value": "bottom", "label": "Bottom"},
                    {"value": "top", "label": "Top"},
                ],
            },
            "show_close": {"type": "boolean", "default": True},
        }
    ),
)


@pytest.fixture
def site(db: None, monkeypatch: pytest.MonkeyPatch) -> Site:
    reset_runtime()
    config: Any = apps.get_app_config("mcms_plugins")
    monkeypatch.setattr(
        config.plugin_manager, "plugins_with_settings", lambda: [PLUGIN]
    )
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


def _manager() -> Any:
    config: Any = apps.get_app_config("mcms_plugins")
    return config.plugin_manager


def test_a_site_without_values_gets_the_defaults(site: Site) -> None:
    other = Site.objects.create(domain="other.example", name="Other")
    PluginSettingsModel.objects.create(
        site=other, plugin="cookie_consent", values={"message": "Elsewhere", "days": 7}
    )

    assert (
        _manager().settings_for(site.id)["cookie_consent"]["message"]
        == "We use cookies."
    )
    values = _manager().settings_for(other.id)["cookie_consent"]
    assert (values["message"], values["days"], values["position"]) == (
        "Elsewhere",
        7,
        "bottom",
    )


def test_the_admin_sets_a_site_s_values(admin_client: Client, site: Site) -> None:
    response = admin_client.post(
        reverse("admin:mcms_plugins_pluginsettingsmodel_add"),
        {"site": site.id, "plugin": "cookie_consent"},
    )
    row = PluginSettingsModel.objects.get()
    change = reverse("admin:mcms_plugins_pluginsettingsmodel_change", args=[row.pk])
    assert response.status_code == 302 and response["Location"] == change

    page = admin_client.get(change).content.decode()
    assert 'name="setting__message"' in page and 'type="color"' in page

    response = admin_client.post(
        change,
        {
            "setting__message": "Cookies help us.",
            "setting__background": "#ffffff",
            "setting__days": "30",
            "setting__position": "top",
            "setting__show_close": "",
        },
    )

    assert response.status_code == 302
    row.refresh_from_db()
    assert row.values == {
        "message": "Cookies help us.",
        "background": "#ffffff",
        "days": 30,
        "position": "top",
        "show_close": False,
    }
    assert row.updated_by == "admin"


def test_the_admin_refuses_values_that_are_not_valid(
    admin_client: Client, site: Site
) -> None:
    row = PluginSettingsModel.objects.create(site=site, plugin="cookie_consent")
    change = reverse("admin:mcms_plugins_pluginsettingsmodel_change", args=[row.pk])

    response = admin_client.post(
        change,
        {
            "setting__background": "#ffffff",
            "setting__days": "99999",
            "setting__position": "",
        },
    )

    assert response.status_code == 200
    assert "3650" in response.content.decode()
    row.refresh_from_db()
    assert row.values == {}


def test_only_superusers_see_plugin_settings(site: Site) -> None:
    user: Any = User.objects.create_user("staff", password="x", is_staff=True)
    user.user_permissions.add(
        *Permission.objects.filter(codename__endswith="pluginsettingsmodel")
    )
    client = Client()
    client.force_login(user)

    response = client.get(reverse("admin:mcms_plugins_pluginsettingsmodel_changelist"))

    assert response.status_code == 403


def test_pages_get_the_values(site: Site) -> None:
    PluginSettingsModel.objects.create(
        site=site,
        plugin="cookie_consent",
        values={"message": "Cookies <help>", "days": 30},
    )
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(
        tree.root_id,
        RenderNode(
            "paragraph", {"content": "Notice: --plugin.cookie_consent.message--"}
        ),
    )
    repository = PageRepository()
    page, _model = repository.create(
        Page(
            identifier="home",
            title="Home",
            slug="home",
            path="/",
            render_tree=tree,
            site_id=site.id,
        )
    )
    repository.publish(page.id)

    html = Client().get("/").content.decode()

    assert "Notice: Cookies &lt;help&gt;" in html
    assert '<script type="application/json" id="mcms-plugin-settings">' in html
    assert '"message":"Cookies \\u003Chelp\\u003E"' in html
    assert "mcms/plugin_settings.js" in html
    assert html.index("mcms/plugin_settings.js") < html.index("/_mcms/plugins/")
    assert "--plugin-cookie-consent-background: #111827;" in html
    assert "--plugin-cookie-consent-days: 30;" in html
