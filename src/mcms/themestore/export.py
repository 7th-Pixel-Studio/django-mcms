"""
Exporting a theme as a store package (M14 "export for the store").

:func:`export_package` writes a stored theme, and optionally some of a
site's layouts and pages as its starter, as the files of a theme package:
``manifest.json``, ``theme.json``, ``layouts/…``, ``pages/…``, the shared
sections they place (``sections/…``), a ``README.md`` and a
``CHANGELOG.md``. A theme installed from a package keeps its templates; the
plugins the exported trees hook into are listed (needing at least the
installed version). The result is checked like any
package; the problems it still has (a picture from another site, an
Unsplash image without a credit…) are returned, so the author can fix them
before pushing the folder to its repository.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from mcms.design.transfer import theme_file_data
from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import PageRepositoryError
from mcms.plugins.manifest import is_valid_version
from mcms.runtime import MCMSRuntime, get_runtime
from mcms.sections.repository import SectionRepository
from mcms.themestore.exceptions import ThemePackageError
from mcms.themestore.models import StoreThemeModel
from mcms.themestore.package import (
    FORMAT_KEY,
    MANIFEST_NAME,
    PACKAGE_FORMAT,
    SECTION_FIELD,
    SHARED_SECTION,
    UNSPLASH_IMAGE,
    PackageFiles,
    ThemePackage,
    bundled_plugins,
    check_package,
    package_digest,
    templates_from_data,
)


@dataclass(slots=True)
class ExportResult:
    """The exported files, and the package check's verdict."""

    files: PackageFiles
    #: The checked package, when it passes.
    package: ThemePackage | None = None
    #: Why it does not pass yet (empty when it does).
    problems: list[str] = field(default_factory=list)

    @property
    def digest(self) -> str:
        """The files' digest (what the store index will list)."""
        return package_digest(self.files)


def _json(data: Any) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _unsplash_images(tree: dict[str, Any]) -> list[str]:
    """Unsplash image addresses (without ``?…``) in a serialized tree."""
    found: list[str] = []

    def walk(node: dict[str, Any]) -> None:
        for key in ("src", "poster"):
            value = node.get("values", {}).get(key)
            if isinstance(value, str) and UNSPLASH_IMAGE.match(value.strip()):
                address = value.strip().split("?", 1)[0]
                if address not in found:
                    found.append(address)
        for child in node.get("children", []):
            walk(child)

    walk(tree.get("tree", {}))
    return found


def _walk(tree: dict[str, Any]) -> list[dict[str, Any]]:
    """Every node of a serialized tree."""
    found: list[dict[str, Any]] = []

    def walk(node: dict[str, Any]) -> None:
        found.append(node)
        for child in node.get("children", []):
            walk(child)

    walk(tree.get("tree", {}))
    return found


def _placed_sections(tree: dict[str, Any]) -> list[str]:
    """Identifiers of the shared sections a serialized tree places."""
    return [
        str(node.get("values", {}).get(SECTION_FIELD) or "")
        for node in _walk(tree)
        if node.get("component_id") == SHARED_SECTION
        and node.get("values", {}).get(SECTION_FIELD)
    ]


def _hooked_plugins(tree: dict[str, Any]) -> list[str]:
    """Identifiers of the plugins a serialized tree's hooks name."""
    found: list[str] = []
    for node in _walk(tree):
        hook = node.get("values", {}).get("plugin")
        if isinstance(hook, str) and hook.strip():
            owner = hook.strip().split(":")[0]
            if owner not in found:
                found.append(owner)
    return found


def export_package(
    theme_identifier: str,
    *,
    version: str,
    author: str = "",
    description: str = "",
    requires_mcms: str = ">=0.4.0",
    package_identifier: str = "",
    name: str = "",
    site_id: int | None = None,
    layouts: list[str] | None = None,
    pages: list[str] | None = None,
    runtime: MCMSRuntime | None = None,
) -> ExportResult:
    """
    Export a stored theme (and a site's layouts and pages) as a package.

    ``layouts`` and ``pages`` are identifiers on the site ``site_id``; pages
    are exported as published (or their newest draft). Their layouts are
    added when not listed. ``package_identifier`` and ``name`` default to
    the theme's.

    Raises
    ------
    ThemePackageError
        If the version is not valid, or a layout or page does not exist.
    """
    if not is_valid_version(version):
        raise ThemePackageError("The version must be MAJOR.MINOR.PATCH (1.0.0).")
    runtime = runtime or get_runtime()
    theme = runtime.theme_repository.get(identifier=theme_identifier)
    identifier = package_identifier or theme_identifier
    theme_data = theme_file_data(theme, runtime.theme_repository)
    metadata = dict(theme_data.get("metadata", {}))
    metadata.update(identifier=identifier, version=version)
    if name:
        metadata["name"] = name
    if author:
        metadata["author"] = author
    theme_data["metadata"] = metadata

    files: PackageFiles = {"theme.json": _json(theme_data)}
    manifest: dict[str, Any] = {
        FORMAT_KEY: PACKAGE_FORMAT,
        "identifier": identifier,
        "name": str(metadata.get("name") or identifier),
        "version": version,
        "description": description or str(metadata.get("description") or ""),
        "author": author or str(metadata.get("author") or ""),
        "requires_mcms": requires_mcms,
        "theme": "theme.json",
        "layouts": [],
        "pages": [],
    }
    images: list[str] = []

    page_records = []
    for page_identifier in pages or []:
        try:
            page = runtime.page_repository.get(
                identifier=page_identifier, status=PageStatus.PUBLISHED, site_id=site_id
            )
        except PageRepositoryError:
            try:
                page = runtime.page_repository.get(
                    identifier=page_identifier, status=None, site_id=site_id
                )
            except PageRepositoryError as error:
                raise ThemePackageError(
                    f"No page {page_identifier!r} on that site."
                ) from error
        page_records.append(page)

    wanted_layouts = list(layouts or [])
    for page in page_records:
        if page.layout and page.layout not in wanted_layouts:
            wanted_layouts.append(page.layout)

    for layout_identifier in wanted_layouts:
        layout = runtime.get_layout(layout_identifier, site_id)
        if layout is None:
            raise ThemePackageError(f"No layout {layout_identifier!r} on that site.")
        tree = runtime.serializer.serialize(layout.render_tree)
        relative = f"layouts/{layout_identifier}.json"
        files[relative] = _json(tree)
        images.extend(item for item in _unsplash_images(tree) if item not in images)
        manifest["layouts"].append(
            {"identifier": layout_identifier, "name": layout.name, "file": relative}
        )

    trees: list[dict[str, Any]] = [
        runtime.serializer.serialize(layout.render_tree)
        for layout in (runtime.get_layout(item, site_id) for item in wanted_layouts)
        if layout is not None
    ]
    for page in page_records:
        tree = runtime.serializer.serialize(page.render_tree)
        trees.append(tree)
        relative = f"pages/{page.identifier}.json"
        files[relative] = _json(tree)
        images.extend(item for item in _unsplash_images(tree) if item not in images)
        manifest["pages"].append(
            {
                "identifier": page.identifier,
                "title": page.title,
                "slug": page.slug,
                "path": page.path,
                "layout": page.layout,
                "file": relative,
                "publish": True,
            }
        )

    # The shared sections the layouts and pages place (as published, or the draft).
    placed: list[str] = []
    for tree in trees:
        placed.extend(item for item in _placed_sections(tree) if item not in placed)
    if placed:
        manifest["sections"] = []
    repository = SectionRepository()
    for section_identifier in placed:
        section = (
            repository.get(site_id, section_identifier) if site_id is not None else None
        )
        if section is None:
            raise ThemePackageError(
                f"No shared section {section_identifier!r} on that site."
            )
        tree = runtime.serializer.serialize(
            section.published_tree or section.draft_tree
        )
        trees.append(tree)
        relative = f"sections/{section_identifier}.json"
        files[relative] = _json(tree)
        images.extend(item for item in _unsplash_images(tree) if item not in images)
        manifest["sections"].append(
            {"identifier": section_identifier, "name": section.name, "file": relative}
        )

    # A theme installed from a package keeps its templates.
    install = StoreThemeModel.objects.filter(theme__identifier=theme_identifier).first()
    kept = templates_from_data(install.package) if install is not None else ()
    if kept:
        manifest["templates"] = []
    for template in kept:
        relative = f"templates/{template.identifier}.json"
        files[relative] = _json(template.tree)
        trees.append(template.tree)
        images.extend(
            item for item in _unsplash_images(template.tree) if item not in images
        )
        entry = {
            "identifier": template.identifier,
            "name": template.name,
            "kind": template.kind,
            "file": relative,
        }
        if template.description:
            entry["description"] = template.description
        manifest["templates"].append(entry)

    # The plugins the hooks name (bundled ones need nothing).
    bundled = bundled_plugins()
    hooked: list[str] = []
    for tree in trees:
        hooked.extend(item for item in _hooked_plugins(tree) if item not in hooked)
    needed = []
    for plugin in hooked:
        if plugin in bundled:
            continue
        record = (
            runtime.plugin_manager.repository.get(plugin)
            if runtime.plugin_manager.repository.exists(plugin)
            else None
        )
        needed.append(
            {"identifier": plugin, "requires": f">={record.version}"}
            if record is not None
            else {"identifier": plugin}
        )
    if needed:
        manifest["plugins"] = needed

    if images:
        # To fill in: the store requires a real credit for each photo.
        manifest["credits"] = [
            {
                "image": address,
                "photographer": "",
                "photographer_url": "https://unsplash.com/@",
                "photo_url": "https://unsplash.com/photos/",
            }
            for address in images
        ]

    files[MANIFEST_NAME] = _json(manifest)
    name = manifest["name"]
    files["README.md"] = (
        f"# {name} (MCMS theme)\n\n{manifest['description']}\n\n"
        f"A theme for [django-mcms](https://github.com/7th-Pixel-Studio/django-mcms) "
        f"{requires_mcms}. Install it from **MCMS Theme store** in the admin, "
        "or with `manage.py mcms_theme install-package <this folder>`.\n"
    ).encode()
    files["CHANGELOG.md"] = (
        "# Changelog\n\n"
        f"## [{version}] - {date.today().isoformat()}\n\n### Added\n\n- First release.\n"
    ).encode()

    result = ExportResult(files=files)
    try:
        result.package = check_package(files)
    except ThemePackageError as error:
        result.problems.append(str(error))
    return result


def write_files(files: PackageFiles, folder: Path) -> list[Path]:
    """Write a package's files into ``folder`` (created; must be empty)."""
    folder = Path(folder)
    if folder.exists() and any(folder.iterdir()):
        raise ThemePackageError(f"{folder} is not empty.")
    written = []
    for relative, content in sorted(files.items()):
        path = folder.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        written.append(path)
    return written
