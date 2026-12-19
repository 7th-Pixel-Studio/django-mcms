"""Shared fixtures for MCMS plugin tests."""

from __future__ import annotations

import json
import zipfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from mcms.plugins import manager as manager_module
from mcms.plugins import settings as plugin_settings
from mcms.plugins.builtin import register_builtin_plugins
from mcms.plugins.exceptions import PluginAlreadyInstalledError, PluginNotFoundError
from mcms.plugins.manager import PluginManager
from mcms.plugins.plugin import MCMSPlugin, PluginSource
from mcms.plugins.registry import PluginRegistry
from mcms.plugins.repository import PluginRecord, VersionRecord
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.serialization import TemplateSerializer


def template_json(identifier: str = "example_card") -> str:
    """Return a valid MCMS template, as plugins ship them."""
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": "Hello"}))
    return TemplateSerializer().to_json(
        TemplateDefinition(
            identifier=identifier,
            name="Example card",
            kind=TemplateKind.COMPONENT,
            tree=tree,
        )
    )


def write_plugin(
    root: Path,
    identifier: str = "example",
    version: str = "1.0.0",
    *,
    dependencies: list[str] | None = None,
    editor: bool = False,
) -> Path:
    """Write a valid plugin package in ``root`` and return ``root``."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "templates").mkdir(exist_ok=True)
    (root / "js").mkdir(exist_ok=True)
    (root / "css").mkdir(exist_ok=True)
    (root / "templates" / "example.json").write_text(template_json(), "utf-8")
    (root / "js" / "example.js").write_text("// Example\n", "utf-8")
    (root / "css" / "example.css").write_text(".example { color: red; }\n", "utf-8")
    manifest: dict[str, object] = {
        "identifier": identifier,
        "name": f"{identifier.title()} Plugin",
        "version": version,
        "author": "7th Pixel Studio",
        "description": "An example plugin.",
        "templates": ["example.json"],
        "js": ["example.js"],
        "css": ["example.css"],
        "dependencies": dependencies or [],
    }
    if editor:
        (root / "editor" / "js").mkdir(parents=True, exist_ok=True)
        (root / "editor" / "js" / "example_editor.js").write_text(
            "// Editor\n", "utf-8"
        )
        manifest["editor_js"] = ["example_editor.js"]
    (root / "plugin.json").write_text(json.dumps(manifest), "utf-8")
    return root


def zip_directory(source: Path, destination: Path, prefix: str = "") -> Path:
    """ZIP a folder (optionally inside a top folder ``prefix``)."""
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, prefix + path.relative_to(source).as_posix())
    return destination


@pytest.fixture
def plugin_directory(tmp_path: Path) -> Path:
    """A valid example plugin package that depends on ``another_plugin``."""
    return write_plugin(tmp_path / "example", dependencies=["another_plugin"])


# --- The manager, with an in-memory database ---------------------------------------


class MemoryRepository:
    """The PluginRepository interface, in memory (versions newest first)."""

    def __init__(self) -> None:
        self.records: dict[str, PluginRecord] = {}
        self.history: dict[str, list[VersionRecord]] = {}

    def all(self) -> list[PluginRecord]:
        return [self.records[key] for key in sorted(self.records)]

    def active(self) -> list[PluginRecord]:
        return [record for record in self.all() if record.active]

    def get(self, identifier: str) -> PluginRecord:
        try:
            return self.records[identifier]
        except KeyError as error:
            raise PluginNotFoundError(identifier) from error

    def exists(self, identifier: str) -> bool:
        return identifier in self.records

    def create(
        self,
        plugin: MCMSPlugin,
        *,
        source: PluginSource,
        reviewed: bool,
        checksum: str,
        installed_by: str = "",
    ) -> PluginRecord:
        if plugin.identifier in self.records:
            raise PluginAlreadyInstalledError(plugin.identifier)
        record = PluginRecord(
            identifier=plugin.identifier,
            version=plugin.version,
            name=plugin.name,
            active=False,
            source=source,
            reviewed=reviewed,
            editor_assets_allowed=False,
            checksum=checksum,
            installed_at=datetime.now(UTC),
            installed_by=installed_by,
        )
        self.records[plugin.identifier] = record
        self.history[plugin.identifier] = [self._entry(record)]
        return record

    def add_version(
        self,
        plugin: MCMSPlugin,
        *,
        source: PluginSource,
        reviewed: bool,
        checksum: str,
        installed_by: str = "",
    ) -> PluginRecord:
        current = self.get(plugin.identifier)
        entries = self.history[plugin.identifier]
        for entry in entries:
            if entry.version == plugin.version and entry.files_kept:
                raise PluginAlreadyInstalledError(plugin.version)
        entries[:] = [entry for entry in entries if entry.version != plugin.version]
        record = replace(
            current,
            version=plugin.version,
            name=plugin.name,
            source=source,
            reviewed=reviewed,
            checksum=checksum,
            installed_by=installed_by,
        )
        entries.insert(0, self._entry(record))
        self.records[plugin.identifier] = record
        return record

    def switch(self, plugin: MCMSPlugin) -> PluginRecord:
        entry = next(
            item
            for item in self.history[plugin.identifier]
            if item.version == plugin.version
        )
        record = replace(
            self.get(plugin.identifier),
            version=plugin.version,
            name=plugin.name,
            source=entry.source,
            reviewed=entry.reviewed,
            checksum=entry.checksum,
        )
        self.records[plugin.identifier] = record
        return record

    def versions(self, identifier: str) -> list[VersionRecord]:
        self.get(identifier)
        return list(self.history[identifier])

    def mark_removed(self, identifier: str, versions: list[str]) -> None:
        self.history[identifier] = [
            replace(entry, files_kept=False) if entry.version in versions else entry
            for entry in self.history[identifier]
        ]

    def set_active(self, identifier: str, active: bool) -> None:
        self.records[identifier] = replace(self.get(identifier), active=active)

    def set_editor_assets_allowed(self, identifier: str, allowed: bool) -> None:
        self.records[identifier] = replace(
            self.get(identifier), editor_assets_allowed=allowed
        )

    def delete(self, identifier: str) -> None:
        self.records.pop(identifier, None)
        self.history.pop(identifier, None)

    @staticmethod
    def _entry(record: PluginRecord) -> VersionRecord:
        return VersionRecord(
            version=record.version,
            source=record.source,
            reviewed=record.reviewed,
            checksum=record.checksum,
            installed_at=record.installed_at,
            installed_by=record.installed_by,
            files_kept=True,
        )


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """MCMS_PLUGINS_ROOT, for the manager."""
    directory = tmp_path / "plugins-root"
    monkeypatch.setattr(plugin_settings, "plugins_root", lambda: directory.resolve())
    return directory


@pytest.fixture
def manager(monkeypatch: pytest.MonkeyPatch) -> PluginManager:
    """A manager with the real bundled plugins and an in-memory repository."""
    bundled = PluginRegistry()
    register_builtin_plugins(bundled)
    # No MCMS_PLUGINS_ROOT unless a test asks for ``root`` (requested after this).
    monkeypatch.setattr(plugin_settings, "plugins_root", lambda: None)
    monkeypatch.setattr(
        plugin_settings,
        "max_upload_size",
        lambda: plugin_settings.DEFAULT_MAX_UPLOAD_SIZE,
    )
    monkeypatch.setattr(
        manager_module,
        "reverse",
        lambda name, kwargs: "/_mcms/plugins/{identifier}/{version}/{path}".format(
            **kwargs
        ),
    )
    return PluginManager(bundled, repository=MemoryRepository())  # type: ignore[arg-type]
