"""Shared fixtures for MCMS plugin tests."""

import json

import pytest


@pytest.fixture
def plugin_directory(tmp_path):
    """Create a valid example plugin package."""

    root = tmp_path / "example"
    root.mkdir()

    directories = (
        "templates",
        "js",
        "css",
        "editor/js",
        "editor/css",
    )

    for directory in directories:
        (root / directory).mkdir(parents=True)

    (root / "templates" / "example.json").write_text(
        "{}",
        encoding="utf-8",
    )

    (root / "js" / "example.js").write_text(
        "// Example",
        encoding="utf-8",
    )

    manifest = {
        "identifier": "example",
        "name": "Example Plugin",
        "version": "1.0.0",
        "author": "7th Pixel Studio",
        "description": "An example plugin.",
        "templates": ["example.json"],
        "js": ["example.js"],
        "dependencies": ["another_plugin"],
    }

    manifest_path = root / "plugin.json"

    manifest_path.write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )

    return root
