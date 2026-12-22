"""
Installed plugins with the database: the admin, the asset view, page tags and
the system checks (M6a).
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client
from django.urls import reverse

import mcms
from mcms.plugins import store as store_module
from mcms.plugins.checks import check_plugins_root
from mcms.plugins.exceptions import PluginStoreError
from mcms.plugins.manager import STORE_CACHE_KEY, PluginManager
from mcms.plugins.models.plugin import PluginModel
from mcms.runtime import get_runtime
from tests.plugins.conftest import write_plugin, zip_directory
from tests.plugins.test_plugin_store import (
    COMMIT,
    FakeStore,
    digest_of,
    github_zip,
    index_entry,
    index_of,
)

User = get_user_model()


def _manager() -> PluginManager:
    config: Any = apps.get_app_config("mcms_plugins")
    manager: PluginManager = config.plugin_manager
    return manager


@pytest.fixture
def plugins_root(settings: Any, tmp_path: Path) -> Path:
    root = tmp_path / "plugins"
    settings.MCMS_PLUGINS_ROOT = root
    settings.MCMS_PLUGIN_STORE_URL = "https://store.test/index.json"
    return root


@pytest.fixture
def superuser_client(db: None) -> Client:
    client = Client()
    client.force_login(User.objects.create_superuser(username="root", password="x"))
    return client


def _zip(tmp_path: Path, **options: Any) -> SimpleUploadedFile:
    archive = zip_directory(
        write_plugin(tmp_path / "src", **options), tmp_path / "p.zip"
    )
    return SimpleUploadedFile("example.zip", archive.read_bytes(), "application/zip")


ADD_URL = "admin:mcms_plugins_pluginmodel_add"
LIST_URL = "admin:mcms_plugins_pluginmodel_changelist"


# --- The list ---------------------------------------------------------------------


def test_the_list_shows_the_bundled_plugins(superuser_client: Client) -> None:
    """O6: bundled plugins have no record, so the admin's list missed them."""
    html = superuser_client.get(reverse(LIST_URL)).content.decode()

    assert "Bundled plugins" in html
    for identifier in (
        "mcms_form",
        "mcms_menu",
        "mcms_motion",
        "mcms_navigation",
        "mcms_popup",
    ):
        assert f"<code>{identifier}</code>" in html
    assert "Installed plugins" in html


# --- Uploading in the admin ---------------------------------------------------------


def test_upload_installs_the_plugin_turned_off(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    response = superuser_client.post(
        reverse(ADD_URL), {"upload": _zip(tmp_path), "understand": "on"}
    )

    assert response.status_code == 302
    model = PluginModel.objects.get(identifier="example")
    assert model.active is False
    assert model.source == "upload"
    assert model.reviewed is False
    assert model.installed_by == "root"
    assert len(model.checksum) == 64
    assert (plugins_root / "example" / "1.0.0" / "plugin.json").is_file()


def test_upload_needs_the_risk_accepted(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    response = superuser_client.post(reverse(ADD_URL), {"upload": _zip(tmp_path)})

    assert response.status_code == 200
    assert b"You must accept this" in response.content
    assert not PluginModel.objects.exists()


def test_a_refused_package_is_explained(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    source = write_plugin(tmp_path / "src")
    (source / "server.py").write_text("import os")
    archive = zip_directory(source, tmp_path / "bad.zip")

    response = superuser_client.post(
        reverse(ADD_URL),
        {
            "upload": SimpleUploadedFile("bad.zip", archive.read_bytes()),
            "understand": "on",
        },
    )

    assert response.status_code == 200
    assert b"server.py" in response.content
    assert b"is not declared in plugin.json" in response.content
    assert not PluginModel.objects.exists()
    assert not (plugins_root / "example").exists()


def test_without_a_plugins_root_the_page_says_so(
    superuser_client: Client, settings: Any
) -> None:
    settings.MCMS_PLUGINS_ROOT = None

    response = superuser_client.get(reverse(ADD_URL))

    assert b"MCMS_PLUGINS_ROOT" in response.content
    assert b'type="file"' not in response.content


def test_only_zip_files_are_accepted(
    superuser_client: Client, plugins_root: Path
) -> None:
    response = superuser_client.post(
        reverse(ADD_URL),
        {"upload": SimpleUploadedFile("x.txt", b"hello"), "understand": "on"},
    )

    assert b"Choose a .zip file." in response.content


# --- Turning on and off, removing --------------------------------------------------------


def test_activating_with_a_missing_dependency_shows_an_error(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    _manager().install(write_plugin(tmp_path / "src", dependencies=["absent"]))
    model = PluginModel.objects.get(identifier="example")

    response = superuser_client.post(
        reverse("admin:mcms_plugins_pluginmodel_change", args=[model.pk]),
        {"active": "on"},
        follow=True,
    )

    assert b"needs these plugins to be on first: absent" in response.content
    assert PluginModel.objects.get(identifier="example").active is False


def test_deleting_in_the_admin_removes_the_files(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    _manager().install(write_plugin(tmp_path / "src"))
    model = PluginModel.objects.get(identifier="example")

    superuser_client.post(
        reverse("admin:mcms_plugins_pluginmodel_delete", args=[model.pk]),
        {"post": "yes"},
    )

    assert not PluginModel.objects.exists()
    assert not (plugins_root / "example").exists()


# --- Serving assets, and the tags on pages ---------------------------------------------


@pytest.mark.django_db
def test_assets_of_active_plugins_are_served(
    plugins_root: Path, tmp_path: Path
) -> None:
    manager = _manager()
    manager.install(write_plugin(tmp_path / "src"))
    url = reverse(
        "mcms-plugin-asset",
        kwargs={"identifier": "example", "version": "1.0.0", "path": "js/example.js"},
    )
    client = Client()

    assert client.get(url).status_code == 404  # off

    manager.activate("example")
    response = client.get(url)

    assert response.status_code == 200
    assert response["Content-Type"] == "text/javascript; charset=utf-8"
    assert "immutable" in response["Cache-Control"]
    assert response["X-Content-Type-Options"] == "nosniff"
    assert b"".join(response.streaming_content) == b"// Example\n"

    manifest_url = url.replace("js/example.js", "plugin.json")
    assert client.get(manifest_url).status_code == 404
    assert client.post(url).status_code == 405


@pytest.mark.django_db
def test_bundled_assets_are_served_without_a_plugins_root(settings: Any) -> None:
    settings.MCMS_PLUGINS_ROOT = None
    url = reverse(
        "mcms-plugin-asset",
        kwargs={
            "identifier": "mcms_popup",
            "version": "1.0.0",
            "path": "js/mcms_popup_runtime.js",
        },
    )

    assert Client().get(url).status_code == 200


@pytest.mark.django_db
def test_page_tags_list_scripts_and_styles(plugins_root: Path, tmp_path: Path) -> None:
    manager = _manager()
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")
    runtime = get_runtime()

    scripts = runtime.plugin_script_tags()
    styles = runtime.plugin_style_tags()

    assert "/_mcms/plugins/example/1.0.0/js/example.js?v=" in scripts
    assert '<script src="/_mcms/plugins/mcms_popup/1.0.0/js/' in scripts
    assert "defer" in scripts
    assert (
        '<link rel="stylesheet" href="/_mcms/plugins/example/1.0.0/css/example.css?v='
        in styles
    )


# --- System checks -----------------------------------------------------------------------


def test_check_reports_an_unset_root(settings: Any) -> None:
    settings.MCMS_PLUGINS_ROOT = None
    assert [message.id for message in check_plugins_root()] == ["mcms_plugins.I001"]


def test_check_refuses_a_root_inside_the_code(settings: Any) -> None:
    settings.MCMS_PLUGINS_ROOT = Path(mcms.__file__).parent / "plugins" / "bundled"
    assert [message.id for message in check_plugins_root()] == ["mcms_plugins.E001"]


def test_check_accepts_a_writable_root(settings: Any, tmp_path: Path) -> None:
    settings.MCMS_PLUGINS_ROOT = tmp_path
    assert check_plugins_root() == []


# --- The store in the admin (M6b) ----------------------------------------------------------

STORE_URL = "admin:mcms_plugins_pluginmodel_store"


@pytest.fixture
def fake_store(
    plugins_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> FakeStore:
    """The store lists ``example`` 1.0.0; requests never reach the network."""
    from django.core.cache import cache

    cache.delete(STORE_CACHE_KEY)
    plugin = write_plugin(tmp_path / "plugin-src")
    fake = FakeStore(
        index_of(index_entry(digest_of(plugin))),
        github_zip(plugin, tmp_path / "a.zip"),
    )
    monkeypatch.setattr(store_module, "fetch_url", fake)
    return fake


def test_the_store_page_lists_plugins(
    superuser_client: Client, fake_store: FakeStore
) -> None:
    response = superuser_client.get(reverse(STORE_URL))

    assert response.status_code == 200
    assert b"Example" in response.content
    assert b'value="Install"' in response.content
    assert COMMIT[:7].encode() in response.content


def test_installing_from_the_store_page(
    superuser_client: Client, fake_store: FakeStore, plugins_root: Path
) -> None:
    response = superuser_client.post(reverse(STORE_URL), {"identifier": "example"})

    assert response.status_code == 302
    model = PluginModel.objects.get(identifier="example")
    assert model.source == "store"
    assert model.reviewed is True
    assert model.active is False
    assert (plugins_root / "example" / "1.0.0").is_dir()

    listing = superuser_client.get(reverse(STORE_URL))
    assert b"Installed (1.0.0)" in listing.content


def test_a_store_that_cannot_be_read_is_explained(
    superuser_client: Client, plugins_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from django.core.cache import cache

    cache.delete(STORE_CACHE_KEY)

    def offline(url: str, timeout: float, max_bytes: int) -> bytes:
        raise PluginStoreError("Could not reach the store: offline")

    monkeypatch.setattr(store_module, "fetch_url", offline)

    response = superuser_client.get(reverse(STORE_URL))

    assert (
        b"The store could not be read: Could not reach the store: offline"
        in response.content
    )


def test_the_store_page_is_for_superusers_only(db: None) -> None:
    client = Client()
    client.force_login(
        User.objects.create_user(username="staff", password="x", is_staff=True)
    )

    assert client.get(reverse(STORE_URL)).status_code in (302, 403)


def test_the_store_index_is_cached(fake_store: FakeStore) -> None:
    manager = _manager()

    manager.store_index()
    manager.store_index()
    assert len([url for url in fake_store.fetched if url.endswith("index.json")]) == 1

    manager.store_index(refresh=True)
    assert len([url for url in fake_store.fetched if url.endswith("index.json")]) == 2


# --- manage.py mcms_plugins -----------------------------------------------------------------


@pytest.mark.django_db
def test_command_installs_lists_turns_on_and_removes(
    plugins_root: Path, tmp_path: Path
) -> None:
    out = io.StringIO()
    source = write_plugin(tmp_path / "src")

    call_command("mcms_plugins", "install", str(source), "--activate", stdout=out)
    call_command("mcms_plugins", "list", stdout=out)
    call_command("mcms_plugins", "deactivate", "example", stdout=out)
    call_command("mcms_plugins", "remove", "example", stdout=out)

    text = out.getvalue()
    assert "example 1.0.0 is installed." in text
    assert "example is on." in text
    assert "mcms_popup 1.0.0  bundled, on" in text
    assert "example 1.0.0  upload, not reviewed, on" in text
    assert "example is removed." in text
    assert not PluginModel.objects.exists()


def test_command_check_prints_the_digest(tmp_path: Path) -> None:
    out = io.StringIO()
    source = write_plugin(tmp_path / "src")

    call_command("mcms_plugins", "check", str(source), stdout=out)

    assert f"sha256: {digest_of(source)}" in out.getvalue()


@pytest.mark.django_db
def test_command_errors_are_command_errors(plugins_root: Path) -> None:
    with pytest.raises(CommandError, match="not installed"):
        call_command("mcms_plugins", "activate", "nothing")


@pytest.mark.django_db
def test_command_installs_from_the_store(
    fake_store: FakeStore, plugins_root: Path
) -> None:
    out = io.StringIO()

    call_command("mcms_plugins", "store", stdout=out)
    call_command("mcms_plugins", "install-store", "example", stdout=out)

    assert "example 1.0.0  Example by 7th Pixel Studio" in out.getvalue()
    assert PluginModel.objects.get(identifier="example").reviewed is True


# --- Updates, rollback and templates (M6c) ----------------------------------------------


def test_uploading_another_version_updates_the_plugin(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    manager = _manager()
    manager.install(write_plugin(tmp_path / "old"))
    manager.activate("example")
    archive = zip_directory(
        write_plugin(tmp_path / "new", version="1.1.0"), tmp_path / "n.zip"
    )

    response = superuser_client.post(
        reverse(ADD_URL),
        {
            "upload": SimpleUploadedFile("n.zip", archive.read_bytes()),
            "understand": "on",
        },
        follow=True,
    )

    assert b"is now version 1.1.0" in response.content
    model = PluginModel.objects.get(identifier="example")
    assert model.version == "1.1.0"
    assert model.active is True
    assert list(model.versions.values_list("version", flat=True)) == ["1.1.0", "1.0.0"]


def test_rolling_back_in_the_admin(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    manager = _manager()
    manager.install(write_plugin(tmp_path / "old"))
    manager.install(write_plugin(tmp_path / "new", version="1.1.0"))
    model = PluginModel.objects.get(identifier="example")
    change_url = reverse("admin:mcms_plugins_pluginmodel_change", args=[model.pk])

    page = superuser_client.get(change_url)
    assert b"Roll back to 1.0.0" in page.content

    response = superuser_client.post(
        reverse("admin:mcms_plugins_pluginmodel_rollback", args=[model.pk]),
        {"version": "1.0.0"},
        follow=True,
    )

    assert b"is back at version 1.0.0" in response.content
    assert PluginModel.objects.get(identifier="example").version == "1.0.0"
    assert (
        superuser_client.get(
            reverse("admin:mcms_plugins_pluginmodel_rollback", args=[model.pk])
        ).status_code
        == 405
    )


def test_the_store_page_offers_updates(
    superuser_client: Client, fake_store: FakeStore, plugins_root: Path, tmp_path: Path
) -> None:
    _manager().install(write_plugin(tmp_path / "old", version="0.9.0"))

    page = superuser_client.get(reverse(STORE_URL))
    assert b"Update 0.9.0 to 1.0.0" in page.content

    response = superuser_client.post(
        reverse(STORE_URL), {"identifier": "example"}, follow=True
    )

    assert b"is updated to 1.0.0" in response.content
    model = PluginModel.objects.get(identifier="example")
    assert model.version == "1.0.0"
    assert model.reviewed is True


def test_removing_a_plugin_others_need_is_refused_before_confirming(
    superuser_client: Client, plugins_root: Path, tmp_path: Path
) -> None:
    manager = _manager()
    manager.install(write_plugin(tmp_path / "base", identifier="base"))
    manager.install(
        write_plugin(tmp_path / "addon", identifier="addon", dependencies=["base"])
    )
    manager.activate("base")
    manager.activate("addon")
    base = PluginModel.objects.get(identifier="base")

    response = superuser_client.get(
        reverse("admin:mcms_plugins_pluginmodel_delete", args=[base.pk]), follow=True
    )

    assert b"cannot be removed: addon" in response.content
    assert PluginModel.objects.filter(identifier="base").exists()


@pytest.mark.django_db
def test_plugin_templates_are_offered_and_added_in_the_editor(
    plugins_root: Path, tmp_path: Path
) -> None:
    from mcms.editor.views import _template_registry

    manager = _manager()
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")

    templates = _template_registry()
    choices = {choice["id"]: choice for choice in templates.choices()}

    assert choices["example/example_card"] == {
        "id": "example/example_card",
        "name": "Example card",
        "plugin": "example",
        "source": "",
    }
    assert templates.get("example/example_card").name == "Example card"
    assert any(choice["plugin"] == "" for choice in choices.values())  # built-in ones


@pytest.mark.django_db
def test_command_versions_and_rollback(plugins_root: Path, tmp_path: Path) -> None:
    out = io.StringIO()
    call_command(
        "mcms_plugins", "install", str(write_plugin(tmp_path / "a")), stdout=out
    )
    call_command(
        "mcms_plugins",
        "install",
        str(write_plugin(tmp_path / "b", version="1.1.0")),
        stdout=out,
    )

    call_command("mcms_plugins", "versions", "example", stdout=out)
    call_command("mcms_plugins", "rollback", "example", stdout=out)

    text = out.getvalue()
    assert "1.1.0" in text and "current" in text
    assert "example is back at version 1.0.0." in text
