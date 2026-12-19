"""
The plugin store (M6b): reading the index, downloading pinned commits, and
installing only what was reviewed. No network: downloads are faked.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any

import pytest

from mcms.plugins import settings as plugin_settings
from mcms.plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginInstallationError,
    PluginStoreError,
)
from mcms.plugins.installer import PluginInstaller
from mcms.plugins.manager import PluginManager
from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.package import check_package
from mcms.plugins.plugin import PluginSource
from mcms.plugins.store import (
    INDEX_FORMAT,
    StoreClient,
    StoreRelease,
    fetch_url,
    parse_index,
)
from tests.plugins.conftest import write_plugin

COMMIT = "0123456789abcdef0123456789abcdef01234567"


def digest_of(directory: Path) -> str:
    """The digest the store lists for a plugin folder."""
    return check_package(directory, PluginManifestLoader().load(directory)).digest


def github_zip(
    plugin: Path, destination: Path, folder: str = "plugins/example"
) -> bytes:
    """A repository archive as codeload.github.com makes it, with the plugin in ``folder``."""
    prefix = f"example-repo-{COMMIT}/"
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(prefix + "README.md", "The repository")
        archive.writestr(prefix + ".github/workflows/ci.yml", "on: push")
        for path in sorted(plugin.rglob("*")):
            if path.is_file():
                inside = f"{folder}/" if folder else ""
                archive.write(
                    path, prefix + inside + path.relative_to(plugin).as_posix()
                )
    return destination.read_bytes()


def index_entry(digest: str, **release: Any) -> dict[str, Any]:
    return {
        "identifier": "example",
        "name": "Example",
        "description": "An example plugin.",
        "author": "7th Pixel Studio",
        "homepage": "https://github.com/7th-Pixel-Studio/example-repo",
        "releases": [
            {
                "version": "1.0.0",
                "repository": "7th-Pixel-Studio/example-repo",
                "commit": COMMIT,
                "path": "plugins/example",
                "sha256": digest,
                **release,
            }
        ],
    }


def index_of(*entries: dict[str, Any]) -> dict[str, Any]:
    return {"format": INDEX_FORMAT, "plugins": list(entries)}


# --- The index ---------------------------------------------------------------------------


def test_parse_a_valid_index() -> None:
    index = parse_index(index_of(index_entry("a" * 64)))

    plugin = index.get("example")
    assert plugin is not None
    assert plugin.latest.commit == COMMIT
    assert plugin.latest.path == "plugins/example"
    assert plugin.latest.archive_url == (
        f"https://codeload.github.com/7th-Pixel-Studio/example-repo/zip/{COMMIT}"
    )
    assert plugin.latest.source_url.endswith(f"/tree/{COMMIT}/plugins/example")
    assert index.get("other") is None


def test_latest_compares_versions_as_numbers() -> None:
    entry = index_entry("a" * 64)
    entry["releases"] = [
        {**entry["releases"][0], "version": "1.9.0"},
        {**entry["releases"][0], "version": "1.10.0"},
    ]

    plugin = parse_index(index_of(entry)).get("example")

    assert plugin is not None
    assert plugin.latest.version == "1.10.0"
    assert plugin.release("1.9.0") is not None
    assert plugin.release("2.0.0") is None


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"commit": "main"}, "40-character commit"),
        ({"commit": COMMIT[:7]}, "40-character commit"),
        ({"repository": "../etc"}, "owner/name"),
        ({"repository": "https://github.com/a/b"}, "owner/name"),
        ({"path": "../outside"}, "folder inside the repository"),
        ({"sha256": "XYZ"}, "64 lower-case hex"),
        ({"version": "v1"}, "MAJOR.MINOR.PATCH"),
    ],
)
def test_invalid_releases_are_refused(change: dict[str, str], message: str) -> None:
    with pytest.raises(PluginStoreError, match=message):
        parse_index(index_of(index_entry("a" * 64, **change)))


def test_invalid_indexes_are_refused() -> None:
    entry = index_entry("a" * 64)
    with pytest.raises(PluginStoreError, match="format"):
        parse_index({"format": 99, "plugins": []})
    with pytest.raises(PluginStoreError, match="JSON object"):
        parse_index([])
    with pytest.raises(PluginStoreError, match="twice"):
        parse_index(index_of(entry, entry))
    with pytest.raises(PluginStoreError, match="version twice"):
        parse_index(index_of({**entry, "releases": entry["releases"] * 2}))
    with pytest.raises(PluginStoreError, match="https"):
        parse_index(index_of({**entry, "homepage": "http://example.com"}))
    with pytest.raises(PluginStoreError, match="identifier"):
        parse_index(index_of({**entry, "identifier": "Bad-Id"}))
    with pytest.raises(PluginStoreError, match="non-empty list"):
        parse_index(index_of({**entry, "releases": []}))


def test_the_client_reads_the_index_through_its_fetcher() -> None:
    calls: list[tuple[str, float, int]] = []

    def fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
        calls.append((url, timeout, max_bytes))
        return json.dumps(index_of(index_entry("a" * 64))).encode()

    index = StoreClient(
        "https://store.test/index.json", timeout=3, fetcher=fetcher
    ).index()

    assert index.get("example") is not None
    assert calls == [("https://store.test/index.json", 3, 2 * 1024 * 1024)]


def test_the_client_refuses_an_index_that_is_not_json() -> None:
    client = StoreClient("https://store.test/i.json", fetcher=lambda *args: b"<html>")
    with pytest.raises(PluginStoreError, match="not valid JSON"):
        client.index()


def test_only_https_is_fetched() -> None:
    with pytest.raises(PluginStoreError, match="https"):
        fetch_url("http://example.com/index.json", 1, 100)


# --- Plugins in a folder of a repository ---------------------------------------------


def test_install_a_plugin_from_a_folder_of_a_repository_archive(tmp_path: Path) -> None:
    plugin = write_plugin(tmp_path / "src")
    archive = tmp_path / "repo.zip"
    github_zip(plugin, archive)

    installed = PluginInstaller(tmp_path / "root").install(
        archive, subdirectory="plugins/example"
    )

    assert installed.plugin.identifier == "example"
    assert installed.summary.digest == digest_of(plugin)
    assert not (
        installed.path / "README.md"
    ).exists()  # the repository's, not the plugin's


@pytest.mark.parametrize("folder", ["missing", "../x", "plugins/../.."])
def test_a_bad_plugin_folder_is_refused(tmp_path: Path, folder: str) -> None:
    archive = tmp_path / "repo.zip"
    github_zip(write_plugin(tmp_path / "src"), archive)

    with pytest.raises(PluginInstallationError):
        PluginInstaller(tmp_path / "root").install(archive, subdirectory=folder)


# --- Installing from the store ---------------------------------------------------------------


class FakeStore:
    """Serves an index and one archive, recording what was fetched."""

    def __init__(self, index: dict[str, Any], archive: bytes) -> None:
        self.index = index
        self.archive = archive
        self.fetched: list[str] = []

    def __call__(self, url: str, timeout: float, max_bytes: int) -> bytes:
        self.fetched.append(url)
        if url.endswith("index.json"):
            return json.dumps(self.index).encode()
        if url.startswith("https://codeload.github.com/"):
            return self.archive
        raise PluginStoreError(f"unexpected URL {url}")


@pytest.fixture
def store(
    manager: PluginManager, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> FakeStore:
    """A fake store listing ``example`` 1.0.0, wired into the manager."""
    plugin = write_plugin(tmp_path / "plugin-src")
    fake = FakeStore(
        index_of(index_entry(digest_of(plugin))), github_zip(plugin, tmp_path / "a.zip")
    )
    monkeypatch.setattr(
        manager,
        "store_client",
        lambda: StoreClient("https://store.test/index.json", fetcher=fake),
    )
    return fake


def _index(store: FakeStore) -> Any:
    return parse_index(store.index)


def test_install_from_the_store(
    manager: PluginManager, root: Path, store: FakeStore
) -> None:
    record = manager.install_from_store(
        "example", index=_index(store), installed_by="root"
    )

    assert record.source is PluginSource.STORE
    assert record.reviewed is True
    assert record.active is False
    assert record.editor_assets_enabled is True
    assert (root / "example" / "1.0.0" / "plugin.json").is_file()
    assert store.fetched == [
        f"https://codeload.github.com/7th-Pixel-Studio/example-repo/zip/{COMMIT}"
    ]


def test_files_that_differ_from_the_review_are_refused(
    manager: PluginManager, root: Path, store: FakeStore
) -> None:
    store.index["plugins"][0]["releases"][0]["sha256"] = "b" * 64

    with pytest.raises(PluginStoreError, match="not the ones that were reviewed"):
        manager.install_from_store("example", index=_index(store))
    assert not (root / "example").exists()
    assert not manager.repository.exists("example")


def test_a_different_version_at_the_commit_is_refused(
    manager: PluginManager, root: Path, store: FakeStore
) -> None:
    store.index["plugins"][0]["releases"][0]["version"] = "2.0.0"

    with pytest.raises(PluginStoreError, match="lists example 2.0.0"):
        manager.install_from_store("example", index=_index(store))
    assert not (root / "example").exists()


def test_unlisted_plugins_and_versions(
    manager: PluginManager, root: Path, store: FakeStore
) -> None:
    with pytest.raises(PluginStoreError, match="no plugin 'other'"):
        manager.install_from_store("other", index=_index(store))
    with pytest.raises(PluginStoreError, match="no version 9.9.9"):
        manager.install_from_store("example", version="9.9.9", index=_index(store))
    assert store.fetched == []


def test_an_installed_plugin_is_not_downloaded_again(
    manager: PluginManager, root: Path, store: FakeStore
) -> None:
    manager.install_from_store("example", index=_index(store))
    store.fetched.clear()

    with pytest.raises(PluginAlreadyInstalledError):
        manager.install_from_store("example", index=_index(store))
    assert store.fetched == []


def test_the_store_can_be_turned_off(
    manager: PluginManager, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(plugin_settings, "store_url", lambda: None)

    with pytest.raises(PluginStoreError, match="turned off"):
        manager.store_client()


def test_store_release_urls() -> None:
    release = StoreRelease(
        version="1.0.0", repository="a/b", commit=COMMIT, sha256="c" * 64
    )

    assert release.source_url == f"https://github.com/a/b/tree/{COMMIT}"


def test_the_digest_follows_the_documented_formula(tmp_path: Path) -> None:
    """The store's checker computes the same digest; keep the formula fixed."""
    import hashlib

    plugin = write_plugin(tmp_path / "src")
    (plugin / ".DS_Store").write_text("ignored")
    expected = hashlib.sha256()
    for path in sorted(
        p.relative_to(plugin).as_posix()
        for p in plugin.rglob("*")
        if p.is_file() and p.name != ".DS_Store"
    ):
        expected.update(path.encode("utf-8") + b"\x00")
        expected.update(hashlib.sha256((plugin / path).read_bytes()).digest())

    assert digest_of(plugin) == expected.hexdigest()


def test_updating_from_the_store(
    manager: PluginManager, root: Path, store: FakeStore, tmp_path: Path
) -> None:
    manager.install(write_plugin(tmp_path / "old", version="0.9.0"))
    manager.activate("example")
    index = _index(store)

    assert manager.available_updates(index) == {"example": "1.0.0"}

    record = manager.install_from_store("example", index=index)

    assert record.version == "1.0.0"
    assert record.reviewed is True
    assert record.source is PluginSource.STORE
    assert record.active is True
    assert manager.available_updates(index) == {}
    assert [entry.version for entry in manager.versions("example")] == [
        "1.0.0",
        "0.9.0",
    ]
    assert manager.rollback("example").reviewed is False  # back to the upload
