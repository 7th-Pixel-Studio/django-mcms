"""Tests for MCMS plugin installation."""

import json
import os
import stat
import zipfile

import pytest

from mcms_plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginInstallationError,
)
from mcms_plugins.installer import PluginInstaller

from pathlib import Path


def create_archive(path, entries):
    """Create a ZIP archive from supplied entries."""

    with zipfile.ZipFile(path, "w") as archive:
        for name, content in entries:
            archive.writestr(name, content)


def create_zip_from_directory(source, destination):
    """Create a ZIP archive preserving the plugin root."""

    with zipfile.ZipFile(destination, "w") as archive:
        for path in source.rglob("*"):
            if path.is_file():
                archive.write(
                    path,
                    path.relative_to(source).as_posix(),
                )


def test_install_directory(plugin_directory, tmp_path):
    """Install a plugin from a directory."""

    root = tmp_path / "installed"

    plugin = PluginInstaller(root).install(plugin_directory)

    assert plugin.identifier == "example"

    assert (
        root / "example" / "1.0.0" / "plugin.json"
    ).is_file()


def test_install_zip(plugin_directory, tmp_path):
    """Install a plugin from a ZIP archive."""

    archive_path = tmp_path / "example.zip"

    create_zip_from_directory(
        plugin_directory,
        archive_path,
    )

    root = tmp_path / "installed"

    plugin = PluginInstaller(root).install(archive_path)

    assert plugin.identifier == "example"

    assert (
        root / "example" / "1.0.0"
        / "templates" / "example.json"
    ).is_file()


def test_reject_duplicate_installation(
    plugin_directory,
    tmp_path,
):
    """The same plugin version cannot be installed twice."""

    installer = PluginInstaller(tmp_path / "installed")

    installer.install(plugin_directory)

    with pytest.raises(PluginAlreadyInstalledError):
        installer.install(plugin_directory)


def test_reject_zip_path_traversal(tmp_path):
    """ZIP extraction cannot escape the staging directory."""

    archive_path = tmp_path / "unsafe.zip"

    create_archive(
        archive_path,
        [("../outside.txt", "malicious")],
    )

    root = tmp_path / "installed"

    with pytest.raises(
        PluginInstallationError,
        match="Unsafe ZIP path",
    ):
        PluginInstaller(root).install(archive_path)

    assert not (tmp_path / "outside.txt").exists()


def test_reject_zip_symlink(tmp_path):
    """ZIP archives cannot install symbolic links."""

    archive_path = tmp_path / "symlink.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        info = zipfile.ZipInfo("malicious")

        info.create_system = 3
        info.external_attr = (
            (stat.S_IFLNK | 0o777) << 16
        )

        archive.writestr(
            info,
            "../../outside.txt",
        )

    with pytest.raises(
        PluginInstallationError,
        match="Unsupported ZIP entry type",
    ):
        PluginInstaller(tmp_path / "installed").install(
            archive_path
        )


def test_reject_file_directory_collision(tmp_path):
    """A ZIP cannot define a file and a child beneath it."""

    archive_path = tmp_path / "collision.zip"

    create_archive(
        archive_path,
        [
            ("plugin", "file"),
            ("plugin/child.txt", "child"),
        ],
    )

    with pytest.raises(
        PluginInstallationError,
        match="collision",
    ):
        PluginInstaller(tmp_path / "installed").install(
            archive_path
        )


def test_reject_excessive_file_count(tmp_path):
    """An archive cannot contain excessive entries."""

    archive_path = tmp_path / "large.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        for index in range(1001):
            archive.writestr(
                f"file_{index}.txt",
                "x",
            )

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(
            archive_path
        )


def test_reject_oversized_archive(tmp_path):
    """Oversized uncompressed files are rejected."""

    archive_path = tmp_path / "large.zip"

    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr(
            "large.txt",
            "x" * (20 * 1024 * 1024 + 1),
            compress_type=zipfile.ZIP_STORED,
        )

    with pytest.raises(
        PluginInstallationError,
        match="size limit",
    ):
        PluginInstaller(tmp_path / "installed").install(
            archive_path
        )


def test_reject_malformed_plugin_archive(tmp_path):
    """A ZIP without a valid manifest is rejected."""

    archive_path = tmp_path / "invalid.zip"

    create_archive(
        archive_path,
        [("plugin.json", "{invalid")],
    )

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(
            archive_path
        )


def test_failed_installation_leaves_no_plugin(
    tmp_path,
):
    """Failed installations must not publish partial plugins."""

    source = tmp_path / "invalid"
    source.mkdir()

    (source / "plugin.json").write_text("{invalid")

    root = tmp_path / "installed"

    with pytest.raises(PluginInstallationError):
        PluginInstaller(root).install(source)

    assert not (root / "invalid").exists()

    assert not list(root.glob(".mcms-install-*"))


def test_reject_directory_symlink(
    plugin_directory,
    tmp_path,
):
    """Local plugin directories cannot contain symlinks."""

    outside = tmp_path / "outside.txt"
    outside.write_text("external")

    (plugin_directory / "malicious.txt").symlink_to(
        outside
    )

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(
            plugin_directory
        )


def test_reject_non_zip_file(tmp_path):
    """Arbitrary files cannot be installed."""

    source = tmp_path / "plugin.txt"
    source.write_text("not a plugin")

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "installed").install(
            source
        )


def test_interrupted_publish_does_not_leave_version(
    plugin_directory,
    tmp_path,
    monkeypatch,
):
    """A failed atomic publish must not leave a partial version."""

    installer = PluginInstaller(tmp_path / "installed")

    def fail_rename(source, destination):
        raise OSError("Simulated disk failure")

    monkeypatch.setattr(
        Path,
        "rename",
        fail_rename,
    )

    with pytest.raises(PluginInstallationError):
        installer.install(plugin_directory)

    assert not (
        installer.root / "example" / "1.0.0"
    ).exists()

    assert not list(
        installer.root.glob("example/*.installing")
    )