"""
The plugin manager (M6a): what is on, installing, dependencies, assets.

The database is replaced by an in-memory repository, so these tests need no
database; ``test_plugin_admin_and_assets.py`` covers the real one.
"""

from __future__ import annotations

import io
from dataclasses import replace
from pathlib import Path

import pytest

from mcms.plugins import settings as plugin_settings
from mcms.plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginDependencyError,
    PluginInstallationError,
    PluginNotFoundError,
    PluginsNotConfiguredError,
)
from mcms.plugins.manager import PluginManager, _dependency_order
from mcms.plugins.plugin import PluginSource
from tests.plugins.conftest import write_plugin, zip_directory


def test_bundled_plugins_are_always_on(manager: PluginManager) -> None:
    identifiers = [enabled.plugin.identifier for enabled in manager.enabled()]

    assert identifiers == [
        "mcms_form",
        "mcms_menu",
        "mcms_motion",
        "mcms_navigation",
        "mcms_popup",
    ]
    assert all(enabled.source is PluginSource.BUNDLED for enabled in manager.enabled())


def test_bundled_asset_urls_carry_version_and_checksum(manager: PluginManager) -> None:
    urls = manager.asset_urls("js")

    assert "/_mcms/plugins/mcms_popup/1.0.0/js/mcms_popup_runtime.js?v=" in "".join(
        urls
    )
    assert all("?v=" in url for url in urls)
    assert manager.asset_urls("editor_js") == [
        url for url in manager.asset_urls("editor_js") if "mcms_popup_editor.js" in url
    ]


def test_unknown_asset_kinds_are_refused(manager: PluginManager) -> None:
    with pytest.raises(ValueError):
        manager.asset_urls("templates")


def test_installing_needs_a_plugins_root(
    manager: PluginManager, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(plugin_settings, "plugins_root", lambda: None)

    assert not manager.configured
    with pytest.raises(PluginsNotConfiguredError, match="MCMS_PLUGINS_ROOT"):
        manager.install(write_plugin(tmp_path / "src"))


def test_install_records_the_plugin_off_and_unreviewed(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    record = manager.install(write_plugin(tmp_path / "src"), installed_by="admin")

    assert record.identifier == "example"
    assert record.active is False
    assert record.reviewed is False
    assert record.source is PluginSource.UPLOAD
    assert len(record.checksum) == 64
    assert record.installed_by == "admin"
    assert (root / "example" / "1.0.0" / "plugin.json").is_file()
    assert "example" not in {e.plugin.identifier for e in manager.enabled()}


def test_bundled_identifiers_cannot_be_installed(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    with pytest.raises(PluginInstallationError, match="ships with MCMS"):
        manager.install(write_plugin(tmp_path / "src", identifier="mcms_popup"))


def test_activate_adds_assets_but_editor_assets_need_permission(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src", editor=True))
    manager.activate("example")

    assert any(
        "/example/1.0.0/js/example.js?v=" in url for url in manager.asset_urls("js")
    )
    assert any(
        "/example/1.0.0/css/example.css" in url for url in manager.asset_urls("css")
    )
    assert not any("example_editor" in url for url in manager.asset_urls("editor_js"))
    assert manager.find_asset("example", "1.0.0", "editor/js/example_editor.js") is None

    manager.set_editor_assets_allowed("example", True)

    assert any("example_editor.js" in url for url in manager.asset_urls("editor_js"))
    assert manager.find_asset("example", "1.0.0", "editor/js/example_editor.js")


def test_find_asset_serves_only_declared_scripts_and_styles(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    assert manager.find_asset("example", "1.0.0", "js/example.js") is None  # off

    manager.activate("example")

    found = manager.find_asset("example", "1.0.0", "js/example.js")
    assert found == (root / "example" / "1.0.0" / "js" / "example.js").resolve()
    for path in (
        "plugin.json",
        "templates/example.json",
        "js/../plugin.json",
        "js/x.js",
    ):
        assert manager.find_asset("example", "1.0.0", path) is None
    assert manager.find_asset("example", "9.9.9", "js/example.js") is None
    assert manager.find_asset("mcms_popup", "1.0.0", "js/mcms_popup_runtime.js")


def test_find_asset_refuses_a_file_replaced_by_a_link(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")
    secret = tmp_path / "secret.js"
    secret.write_text("secret")
    script = root / "example" / "1.0.0" / "js" / "example.js"
    script.unlink()
    script.symlink_to(secret)

    assert manager.find_asset("example", "1.0.0", "js/example.js") is None


def test_dependencies_must_be_on_first(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "base", identifier="base"))
    manager.install(
        write_plugin(tmp_path / "addon", identifier="addon", dependencies=["base"])
    )

    with pytest.raises(
        PluginDependencyError, match="needs these plugins to be on first: base"
    ):
        manager.activate("addon")

    manager.activate("base")
    manager.activate("addon")
    order = [enabled.plugin.identifier for enabled in manager.enabled()]
    assert order.index("base") < order.index("addon")

    with pytest.raises(PluginDependencyError, match="addon depends on it"):
        manager.deactivate("base")
    with pytest.raises(PluginDependencyError, match="cannot be removed"):
        manager.uninstall("base")

    manager.deactivate("addon")
    manager.deactivate("base")


def test_bundled_plugins_satisfy_dependencies(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src", dependencies=["mcms_popup"]))

    manager.activate("example")

    assert "example" in manager.enabled_identifiers()


def test_uninstall_removes_record_and_files(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")

    manager.uninstall("example")

    assert not (root / "example").exists()
    assert "example" not in manager.enabled_identifiers()
    with pytest.raises(PluginNotFoundError):
        manager.uninstall("example")


def test_an_active_plugin_with_broken_files_is_left_out(
    manager: PluginManager, root: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")
    (root / "example" / "1.0.0" / "plugin.json").unlink()
    manager._manifests.clear()

    identifiers = [enabled.plugin.identifier for enabled in manager.enabled()]

    assert "example" not in identifiers
    assert "cannot be loaded" in caplog.text


def test_install_upload_streams_into_the_plugins_root(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    archive = zip_directory(write_plugin(tmp_path / "src"), tmp_path / "p.zip")

    record = manager.install_upload(
        io.BytesIO(archive.read_bytes()), installed_by="root"
    )

    assert record.identifier == "example"
    assert not list((root / ".staging").glob("upload-*"))


def test_install_upload_refuses_large_files(
    manager: PluginManager, root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(plugin_settings, "max_upload_size", lambda: 1024)

    with pytest.raises(PluginInstallationError, match="larger than"):
        manager.install_upload(io.BytesIO(b"x" * 2048))
    assert not list((root / ".staging").glob("upload-*"))


def test_dependency_order_ignores_missing_and_cycles(manager: PluginManager) -> None:
    enabled = manager.enabled()
    a = replace(
        enabled[0],
        plugin=replace(enabled[0].plugin, identifier="a", dependencies=["b"]),
    )
    b = replace(
        enabled[0],
        plugin=replace(enabled[0].plugin, identifier="b", dependencies=["a", "zz"]),
    )

    order = [item.plugin.identifier for item in _dependency_order([a, b])]

    assert sorted(order) == ["a", "b"]


# --- Updates and rollback (M6c) ---------------------------------------------------------


def _install_versions(manager: PluginManager, tmp_path: Path, *versions: str) -> None:
    for version in versions:
        manager.install(write_plugin(tmp_path / f"src-{version}", version=version))


def test_installing_another_version_updates_and_keeps_the_old_one(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0")
    manager.activate("example")

    record = manager.install(write_plugin(tmp_path / "v2", version="1.1.0"))

    assert record.version == "1.1.0"
    assert record.active is True  # stays on
    assert (root / "example" / "1.0.0").is_dir()
    assert [entry.version for entry in manager.versions("example")] == [
        "1.1.0",
        "1.0.0",
    ]
    assert any(
        "/example/1.1.0/js/example.js" in url for url in manager.asset_urls("js")
    )


def test_the_same_version_again_is_refused(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0", "1.1.0")

    with pytest.raises(PluginAlreadyInstalledError, match="roll back"):
        manager.install(write_plugin(tmp_path / "again", version="1.0.0"))
    with pytest.raises(PluginAlreadyInstalledError):
        manager.install(write_plugin(tmp_path / "again2", version="1.1.0"))


def test_only_the_newest_versions_keep_their_files(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0", "1.1.0", "1.2.0", "1.3.0")

    assert not (root / "example" / "1.0.0").exists()
    assert {p.name for p in (root / "example").iterdir() if p.is_dir()} == {
        "1.1.0",
        "1.2.0",
        "1.3.0",
    }
    kept = {entry.version: entry.files_kept for entry in manager.versions("example")}
    assert kept == {"1.3.0": True, "1.2.0": True, "1.1.0": True, "1.0.0": False}

    # A version whose files were removed can be installed again.
    record = manager.install(write_plugin(tmp_path / "old", version="1.0.0"))
    assert record.version == "1.0.0"
    assert (root / "example" / "1.0.0").is_dir()


def test_an_update_needing_a_missing_plugin_is_refused_while_on(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0")
    manager.activate("example")

    with pytest.raises(PluginDependencyError, match="needs these plugins"):
        manager.install(
            write_plugin(tmp_path / "v2", version="2.0.0", dependencies=["absent"])
        )
    assert manager.repository.get("example").version == "1.0.0"
    assert not (root / "example" / "2.0.0").exists()


def test_rollback_goes_back_to_the_previous_version(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0", "1.1.0", "1.2.0")
    manager.activate("example")

    assert manager.rollback("example").version == "1.1.0"
    assert manager.repository.get("example").active is True
    assert manager.rollback("example", "1.2.0").version == "1.2.0"
    assert manager.rollback("example", "1.0.0").version == "1.0.0"
    assert any("/example/1.0.0/" in url for url in manager.asset_urls("js"))


def test_rollback_needs_a_kept_version(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0")

    with pytest.raises(PluginNotFoundError, match="no earlier version"):
        manager.rollback("example")
    with pytest.raises(PluginNotFoundError, match="version 9.9.9"):
        manager.rollback("example", "9.9.9")


def test_rollback_refuses_missing_files(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    import shutil

    _install_versions(manager, tmp_path, "1.0.0", "1.1.0")
    shutil.rmtree(root / "example" / "1.0.0")

    with pytest.raises(PluginInstallationError, match="missing or invalid"):
        manager.rollback("example")
    assert manager.repository.get("example").version == "1.1.0"


def test_uninstall_removes_every_version(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    _install_versions(manager, tmp_path, "1.0.0", "1.1.0")

    manager.uninstall("example")

    assert not (root / "example").exists()


# --- Plugin templates (M6c) --------------------------------------------------------------


def test_templates_of_plugins_that_are_on(
    manager: PluginManager, root: Path, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    assert manager.templates() == {}

    manager.activate("example")
    templates = manager.templates()

    assert list(templates) == ["example/example_card"]
    assert templates["example/example_card"].name == "Example card"
    assert len(templates["example/example_card"].tree.children_mapping) == 2


def test_a_broken_template_is_left_out(
    manager: PluginManager,
    root: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    manager.install(write_plugin(tmp_path / "src"))
    manager.activate("example")
    (root / "example" / "1.0.0" / "templates" / "example.json").write_text("{}")

    assert manager.templates() == {}
    assert "cannot be read" in caplog.text
