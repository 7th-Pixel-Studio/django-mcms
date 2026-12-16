"""
Seed bundle discovery and manifest parsing.

Manifest format (``manifest.json``)::

    {
      "identifier": "blog",
      "name": "Blog starter",
      "description": "An editorial blog with a home page.",
      "theme": "theme.json",
      "layouts": [
        {"identifier": "main", "name": "Main", "file": "layouts/main.json"}
      ],
      "pages": [
        {
          "identifier": "home", "title": "Home", "slug": "home", "path": "/",
          "layout": "main", "file": "pages/home.json", "publish": true
        }
      ]
    }

``theme``, ``layouts`` and ``pages`` are optional. ``file`` paths are relative
to the bundle folder and may not leave it. A page's ``layout`` must be one of
the bundle's layouts or one that already exists on the target site.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from django.conf import settings

from mcms.core.exceptions import MCMSError

#: File name of a bundle's manifest.
MANIFEST_NAME: str = "manifest.json"

#: Folder of bundles that ship with MCMS (baseline themes arrive in M4).
BUILTIN_BUNDLES_DIR: Path = Path(__file__).resolve().parent / "bundles"


class SeedError(MCMSError):
    """Raised when a seed bundle is missing, malformed or cannot be loaded."""


@dataclass(frozen=True, slots=True)
class SeedLayout:
    """One layout listed in a manifest."""

    identifier: str
    name: str
    file: Path


@dataclass(frozen=True, slots=True)
class SeedPage:
    """One page listed in a manifest."""

    identifier: str
    title: str
    slug: str
    path: str
    file: Path
    layout: str | None = None
    publish: bool = True


@dataclass(frozen=True, slots=True)
class SeedBundle:
    """A parsed bundle: its manifest and the absolute paths of its files."""

    identifier: str
    name: str
    description: str
    root: Path
    theme: Path | None = None
    layouts: tuple[SeedLayout, ...] = field(default_factory=tuple)
    pages: tuple[SeedPage, ...] = field(default_factory=tuple)


def seed_directories() -> list[Path]:
    """Return the folders searched for bundles: built-in first, then settings."""
    configured = getattr(settings, "MCMS_SEED_DIRS", ())
    return [BUILTIN_BUNDLES_DIR, *(Path(directory) for directory in configured)]


def discover_bundles() -> dict[str, SeedBundle]:
    """
    Return every bundle found, keyed by identifier.

    Raises
    ------
    SeedError
        If a manifest is malformed, or two bundles share an identifier.
    """
    bundles: dict[str, SeedBundle] = {}
    for directory in seed_directories():
        if not directory.is_dir():
            continue
        for manifest in sorted(directory.glob(f"*/{MANIFEST_NAME}")):
            bundle = read_bundle(manifest.parent)
            if bundle.identifier in bundles:
                raise SeedError(
                    f"Two seed bundles use the identifier {bundle.identifier!r}: "
                    f"{bundles[bundle.identifier].root} and {bundle.root}."
                )
            bundles[bundle.identifier] = bundle
    return bundles


def get_bundle(identifier: str) -> SeedBundle:
    """
    Return the bundle with ``identifier``.

    Raises
    ------
    SeedError
        If no bundle has this identifier; the message lists those that exist.
    """
    bundles = discover_bundles()
    if identifier not in bundles:
        known = ", ".join(sorted(bundles)) or "none"
        raise SeedError(f"No seed bundle {identifier!r}. Available: {known}.")
    return bundles[identifier]


def read_bundle(root: Path) -> SeedBundle:
    """
    Parse the bundle in folder ``root``.

    Raises
    ------
    SeedError
        If the manifest is missing, is not valid JSON, lacks a required key, or
        refers to a file that is missing or outside the bundle.
    """
    manifest_path = root / MANIFEST_NAME
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise SeedError(f"{root} has no {MANIFEST_NAME}.") from error
    except json.JSONDecodeError as error:
        raise SeedError(f"{manifest_path} is not valid JSON: {error}") from error
    if not isinstance(data, dict):
        raise SeedError(f"{manifest_path} must contain a JSON object.")

    where = str(manifest_path)
    theme_file = data.get("theme")
    return SeedBundle(
        identifier=_text(data, "identifier", where),
        name=_text(data, "name", where),
        description=str(data.get("description", "")),
        root=root,
        theme=_file(root, theme_file, where) if theme_file is not None else None,
        layouts=tuple(
            SeedLayout(
                identifier=_text(item, "identifier", where),
                name=_text(item, "name", where),
                file=_file(root, item.get("file"), where),
            )
            for item in _items(data, "layouts", where)
        ),
        pages=tuple(
            SeedPage(
                identifier=_text(item, "identifier", where),
                title=_text(item, "title", where),
                slug=_text(item, "slug", where),
                path=_text(item, "path", where),
                file=_file(root, item.get("file"), where),
                layout=item.get("layout"),
                publish=bool(item.get("publish", True)),
            )
            for item in _items(data, "pages", where)
        ),
    )


def _text(data: dict[str, Any], key: str, where: str) -> str:
    """Return a required, non-empty string from a manifest object."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SeedError(f"{where}: {key!r} must be a non-empty string.")
    return value


def _items(data: dict[str, Any], key: str, where: str) -> list[dict[str, Any]]:
    """Return an optional list of objects from a manifest."""
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(i, dict) for i in value):
        raise SeedError(f"{where}: {key!r} must be a list of objects.")
    return value


def _file(root: Path, relative: object, where: str) -> Path:
    """Return the absolute path of a file inside the bundle."""
    if not isinstance(relative, str) or not relative:
        raise SeedError(f"{where}: every 'file' must be a path inside the bundle.")
    parts = PurePosixPath(relative.replace("\\", "/"))
    if parts.is_absolute() or ".." in parts.parts:
        raise SeedError(f"{where}: {relative!r} must stay inside the bundle folder.")
    path = root.joinpath(*parts.parts)
    if not path.is_file():
        raise SeedError(f"{where}: {relative!r} does not exist.")
    return path
