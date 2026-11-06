"""Tests for MCMS plugin manifest validation."""

import json

import pytest

from mcms_plugins.exceptions import PluginManifestError
from mcms_plugins.manifest import PluginManifestLoader


def test_load_valid_manifest(plugin_directory):
    """A valid manifest produces an MCMSPlugin."""

    plugin = PluginManifestLoader().load(plugin_directory)

    assert plugin.identifier == "example"
    assert plugin.version == "1.0.0"
    assert plugin.templates == ["example.json"]
    assert plugin.js == ["example.js"]
    assert plugin.dependencies == ["another_plugin"]


def test_reject_unexpected_manifest_field(plugin_directory):
    """Unknown manifest fields are rejected."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["python"] = ["plugin.py"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="Unexpected manifest fields",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_missing_required_field(plugin_directory):
    """Required metadata cannot be omitted."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    del data["author"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="Missing required fields",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_malformed_json(plugin_directory):
    """Malformed JSON is rejected."""

    path = plugin_directory / "plugin.json"
    path.write_text("{invalid json")

    with pytest.raises(PluginManifestError):
        PluginManifestLoader().load(plugin_directory)


def test_reject_duplicate_json_keys(plugin_directory):
    """Duplicate JSON keys are rejected."""

    path = plugin_directory / "plugin.json"

    path.write_text(
        '{"identifier": "example", "identifier": "another"}'
    )

    with pytest.raises(
        PluginManifestError,
        match="Duplicate manifest key",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_oversized_manifest(plugin_directory):
    """Manifest size is bounded."""

    path = plugin_directory / "plugin.json"

    path.write_text(" " * (1024 * 1024 + 1))

    with pytest.raises(
        PluginManifestError,
        match="maximum allowed size",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_long_metadata(plugin_directory):
    """Metadata values cannot exceed configured limits."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["description"] = "A" * 2001

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="description",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_invalid_resource_path(plugin_directory):
    """Resource paths cannot escape their directory."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["templates"] = ["../../outside.json"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="Unsafe resource path",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_missing_resource(plugin_directory):
    """Declared resources must exist."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["templates"] = ["missing.json"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_resource_symlink(plugin_directory, tmp_path):
    """Resources cannot point through symbolic links."""

    outside = tmp_path / "outside.json"
    outside.write_text("{}")

    resource = (
        plugin_directory / "templates" / "external.json"
    )

    resource.symlink_to(outside)

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["templates"] = ["external.json"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="Symbolic links",
    ):
        PluginManifestLoader().load(plugin_directory)


def test_reject_symlinked_resource_directory(
    plugin_directory,
    tmp_path,
):
    """Resource directories cannot be symbolic links."""

    templates = plugin_directory / "templates"

    templates.rename(
        plugin_directory / "templates_original"
    )

    outside = tmp_path / "outside"
    outside.mkdir()

    (outside / "example.json").write_text("{}")

    templates.symlink_to(
        outside,
        target_is_directory=True,
    )

    with pytest.raises(PluginManifestError):
        PluginManifestLoader().load(plugin_directory)


def test_reject_invalid_dependencies(plugin_directory):
    """Dependency identifiers must be valid."""

    path = plugin_directory / "plugin.json"
    data = json.loads(path.read_text())

    data["dependencies"] = ["../malicious"]

    path.write_text(json.dumps(data))

    with pytest.raises(
        PluginManifestError,
        match="Invalid dependency",
    ):
        PluginManifestLoader().load(plugin_directory)