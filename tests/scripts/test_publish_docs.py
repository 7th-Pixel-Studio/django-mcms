"""
Publishing the documentation site (M11): every version in its own folder,
``latest/`` the newest release, and the version menu's list.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "publish_docs.py"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("publish_docs", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


publish_docs = _script()


def _build(folder: Path, text: str) -> Path:
    folder.mkdir(parents=True)
    (folder / "index.html").write_text(text)
    (folder / "_static").mkdir()
    (folder / "_static" / "app.css").write_text("body {}")
    return folder


def test_versions_sort_by_number_with_pre_releases_first() -> None:
    names = ["0.10.0", "0.2.0", "0.2.0rc1", "1.0.0", "0.9.1"]

    assert sorted(names, key=publish_docs.version_key, reverse=True) == [
        "1.0.0",
        "0.10.0",
        "0.9.1",
        "0.2.0",
        "0.2.0rc1",
    ]


def test_publishing_releases_and_dev(tmp_path: Path) -> None:
    site = tmp_path / "site"
    base = "https://example.org/docs"

    publish_docs.publish(_build(tmp_path / "b1", "0.2.0"), site, "0.2.0", base)
    publish_docs.publish(_build(tmp_path / "b2", "dev"), site, "dev", base)
    publish_docs.publish(_build(tmp_path / "b3", "0.3.0"), site, "0.3.0", base)

    assert (site / "latest" / "index.html").read_text() == "0.3.0"
    assert (site / "0.2.0" / "index.html").read_text() == "0.2.0"
    assert (site / "0.3.0" / "_static" / "app.css").exists()
    assert (site / ".nojekyll").exists()
    assert 'url=latest/"' in (site / "index.html").read_text()
    entries = json.loads((site / "switcher.json").read_text())
    assert [entry["version"] for entry in entries] == ["dev", "0.3.0", "0.2.0"]
    assert entries[1] == {
        "name": "0.3.0 (latest)",
        "version": "0.3.0",
        "url": "https://example.org/docs/0.3.0/",
        "preferred": True,
    }


def test_publishing_a_version_again_replaces_it(tmp_path: Path) -> None:
    site = tmp_path / "site"
    publish_docs.publish(_build(tmp_path / "b1", "old"), site, "0.2.0")
    (site / "0.2.0" / "stale.html").write_text("stale")

    publish_docs.publish(_build(tmp_path / "b2", "new"), site, "0.2.0")

    assert (site / "0.2.0" / "index.html").read_text() == "new"
    assert not (site / "0.2.0" / "stale.html").exists()
    assert (site / "latest" / "index.html").read_text() == "new"


def test_a_pre_release_is_listed_but_not_latest(tmp_path: Path) -> None:
    site = tmp_path / "site"
    publish_docs.publish(_build(tmp_path / "b1", "dev"), site, "dev")
    publish_docs.publish(_build(tmp_path / "b2", "rc"), site, "0.2.0rc1")

    entries = json.loads((site / "switcher.json").read_text())

    assert not (site / "latest").exists()
    assert 'url=0.2.0rc1/"' in (site / "index.html").read_text()
    assert [entry["version"] for entry in entries] == ["dev", "0.2.0rc1"]
    assert all("preferred" not in entry for entry in entries)


@pytest.mark.parametrize("version", ["latest", "v0.2.0", "../x", "main"])
def test_only_dev_and_releases_are_published(tmp_path: Path, version: str) -> None:
    with pytest.raises(ValueError):
        publish_docs.publish(_build(tmp_path / "b", "x"), tmp_path / "site", version)


def test_a_folder_without_a_build_is_refused(tmp_path: Path) -> None:
    (tmp_path / "empty").mkdir()

    with pytest.raises(ValueError, match="no index.html"):
        publish_docs.publish(tmp_path / "empty", tmp_path / "site", "dev")
