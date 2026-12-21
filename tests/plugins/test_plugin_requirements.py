"""
Which MCMS versions a plugin works with: ``requires_mcms`` (0.3.0), in
``plugin.json`` and in store releases.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from mcms.plugins import requirements
from mcms.plugins.exceptions import PluginManifestError, PluginStoreError
from mcms.plugins.manager import PluginManager
from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.requirements import (
    normalise,
    parse_requirement,
    running_version,
    satisfies,
)
from mcms.plugins.store import StoreClient, parse_index
from tests.plugins.conftest import write_plugin
from tests.plugins.test_plugin_store import FakeStore, index_entry, index_of


@pytest.fixture
def on_0_3_0(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pretend the running MCMS is 0.3.0."""
    monkeypatch.setattr(requirements, "__version__", "0.3.0")


# --- Reading and comparing ------------------------------------------------------------


def test_parse_one_or_more_comparisons() -> None:
    assert parse_requirement(">=0.3.0") == ((">=", (0, 3, 0)),)
    assert parse_requirement(" >= 0.3.0 , <2.0.0 ") == (
        (">=", (0, 3, 0)),
        ("<", (2, 0, 0)),
    )
    assert parse_requirement("") == ()


@pytest.mark.parametrize(
    "text", ["0.3.0", "~=0.3", ">=0.3", ">=v0.3.0", ">=0.3.0,", "=>0.3.0", "x" * 101]
)
def test_invalid_requirements_are_refused(text: str) -> None:
    with pytest.raises(ValueError):
        parse_requirement(text)


@pytest.mark.parametrize(
    ("requirement", "met"),
    [
        ("", True),
        (">=0.3.0", True),
        (">0.3.0", False),
        ("<=0.3.0", True),
        ("<0.3.0", False),
        ("==0.3.0", True),
        (">=0.2.0, <1.0.0", True),
        (">=0.4.0", False),
        (">=0.10.0", False),
        ("nonsense", False),
    ],
)
def test_satisfies(on_0_3_0: None, requirement: str, met: bool) -> None:
    assert satisfies(requirement) is met


def test_a_version_suffix_is_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(requirements, "__version__", "0.4.0rc1")

    assert running_version() == "0.4.0"
    assert satisfies(">=0.4.0")


def test_normalise() -> None:
    assert normalise(" >= 0.3.0 ,<2.0.0") == ">=0.3.0, <2.0.0"


# --- plugin.json ----------------------------------------------------------------------


def _with_requirement(tmp_path: Path, value: Any) -> Path:
    plugin = write_plugin(tmp_path / "plugin")
    manifest = json.loads((plugin / "plugin.json").read_text("utf-8"))
    manifest["requires_mcms"] = value
    (plugin / "plugin.json").write_text(json.dumps(manifest), "utf-8")
    return plugin


def test_a_met_requirement_is_kept(tmp_path: Path, on_0_3_0: None) -> None:
    plugin = PluginManifestLoader().load(_with_requirement(tmp_path, ">=0.3.0"))

    assert plugin.requires_mcms == ">=0.3.0"


def test_without_a_requirement_any_version_works(tmp_path: Path) -> None:
    assert PluginManifestLoader().load(write_plugin(tmp_path / "p")).requires_mcms == ""


def test_an_unmet_requirement_is_refused(tmp_path: Path, on_0_3_0: None) -> None:
    with pytest.raises(
        PluginManifestError, match=r"needs MCMS >=0\.4\.0.*runs MCMS 0\.3\.0"
    ):
        PluginManifestLoader().load(_with_requirement(tmp_path, ">=0.4.0"))


@pytest.mark.parametrize("value", [3, ">=0.3", "0.3.0"])
def test_an_invalid_requirement_is_refused(tmp_path: Path, value: Any) -> None:
    with pytest.raises(PluginManifestError, match="requires_mcms"):
        PluginManifestLoader().load(_with_requirement(tmp_path, value))


# --- The store ------------------------------------------------------------------------


def _two_releases(new_requirement: str) -> dict[str, Any]:
    entry = index_entry("a" * 64)
    first = entry["releases"][0]
    entry["releases"] = [
        {**first, "version": "1.0.0"},
        {**first, "version": "2.0.0", "requires_mcms": new_requirement},
    ]
    return index_of(entry)


def test_latest_is_the_newest_release_this_mcms_meets(on_0_3_0: None) -> None:
    plugin = parse_index(_two_releases(">=0.4.0")).get("example")

    assert plugin is not None
    assert plugin.latest.version == "1.0.0"
    release = plugin.release("2.0.0")
    assert release is not None
    assert release.requires_mcms == ">=0.4.0"
    assert release.compatible is False


def test_latest_is_the_newest_when_it_is_met(on_0_3_0: None) -> None:
    plugin = parse_index(_two_releases(">=0.3.0")).get("example")

    assert plugin is not None
    assert plugin.latest.version == "2.0.0"


def test_an_invalid_store_requirement_is_refused() -> None:
    with pytest.raises(PluginStoreError, match="requires_mcms"):
        parse_index(index_of(index_entry("a" * 64, requires_mcms="0.3")))


def test_an_unmet_store_release_is_not_downloaded(
    manager: PluginManager, on_0_3_0: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake = FakeStore(_two_releases(">=0.4.0"), b"")
    monkeypatch.setattr(
        manager,
        "store_client",
        lambda: StoreClient("https://store.test/index.json", fetcher=fake),
    )

    with pytest.raises(PluginStoreError, match=r"needs MCMS >=0\.4\.0"):
        manager.install_from_store(
            "example", version="2.0.0", index=parse_index(fake.index)
        )
    assert fake.fetched == []
