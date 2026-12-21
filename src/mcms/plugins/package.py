"""
Checking a whole plugin package (after its manifest).

A package may only hold ``plugin.json``, the files it declares, and a few
documentation files (``README``, ``LICENSE``, ``CHANGELOG``). So it carries no
code for the server, no HTML, nothing it does not announce. Scripts and styles
must be UTF-8 text, and templates must be valid MCMS templates.
"""

from __future__ import annotations

import hashlib
import os
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from mcms.core.exceptions import MCMSError
from mcms.plugins.exceptions import PluginPackageError
from mcms.plugins.plugin import RESOURCE_DIRECTORIES, MCMSPlugin

#: Documentation files a package may have at its root, besides its resources.
EXTRA_FILES: Final[frozenset[str]] = frozenset(
    {
        "README.md",
        "README.txt",
        "LICENSE",
        "LICENSE.md",
        "LICENSE.txt",
        "CHANGELOG.md",
    }
)

#: Files created by operating systems; ignored inside packages.
IGNORED_FILES: Final[frozenset[str]] = frozenset({".DS_Store", "Thumbs.db"})

#: Version-control data (a ``.git`` folder, or the ``.git`` file of a
#: worktree), at any depth: left out of checks, checksums and installs, so a
#: plugin can be checked or installed straight from its clone. GitHub's
#: archives never contain them, so checksums match the store's.
IGNORED_VCS: Final[frozenset[str]] = frozenset({".git", ".hg", ".svn"})


@dataclass(frozen=True, slots=True)
class PackageSummary:
    """What a checked package holds."""

    #: Number of files.
    files: int
    #: Total size in bytes.
    size: int
    #: SHA-256 of the package's contents (paths and bytes), in hex. Equal for
    #: equal contents however the package was zipped.
    digest: str


def check_package(directory: Path, plugin: MCMSPlugin) -> PackageSummary:
    """
    Check every file of the plugin package in ``directory``.

    ``plugin`` is its manifest, already validated.

    Raises
    ------
    PluginPackageError
        If the package has an undeclared file, a link or special file, a
        script or style that is not UTF-8, or an invalid template.
    """
    declared = {"plugin.json", *plugin.resource_paths()}
    files: list[tuple[str, Path]] = []

    for current_root, directories, filenames in os.walk(directory, followlinks=False):
        current = Path(current_root)
        directories[:] = [name for name in directories if name not in IGNORED_VCS]
        for name in directories:
            if stat.S_ISLNK((current / name).lstat().st_mode):
                raise PluginPackageError(f"Symbolic links are not allowed: {name}")
        for name in filenames:
            path = current / name
            relative = path.relative_to(directory).as_posix()
            if name in IGNORED_FILES or name in IGNORED_VCS:
                continue
            mode = path.lstat().st_mode
            if not stat.S_ISREG(mode):
                raise PluginPackageError(f"Only regular files are allowed: {relative}")
            if relative not in declared and relative not in EXTRA_FILES:
                raise PluginPackageError(
                    f"'{relative}' is not declared in plugin.json. A plugin may "
                    "only contain plugin.json, the files it declares, and "
                    "README, LICENSE or CHANGELOG files."
                )
            files.append((relative, path))

    for kind in ("js", "css", "editor_js", "editor_css"):
        for name in plugin.resources(kind):
            _read_text(directory / RESOURCE_DIRECTORIES[kind] / name, f"{kind}/{name}")

    for name in plugin.templates:
        _check_template(directory / "templates" / name, name)

    digest = hashlib.sha256()
    size = 0
    for relative, path in sorted(files):
        content = path.read_bytes()
        size += len(content)
        digest.update(relative.encode("utf-8") + b"\x00")
        digest.update(hashlib.sha256(content).digest())

    return PackageSummary(files=len(files), size=size, digest=digest.hexdigest())


def _read_text(path: Path, label: str) -> str:
    """Return a file's text; it must be UTF-8."""
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        raise PluginPackageError(f"'{label}' is not UTF-8 text.") from error


def _check_template(path: Path, name: str) -> None:
    """Check that a template file is a valid MCMS template (JSON)."""
    from mcms.templates.serialization import TemplateSerializer
    from mcms.templates.validator import validate_template

    text = _read_text(path, f"templates/{name}")
    try:
        template = TemplateSerializer().from_json(text)
        validate_template(template)
        # Its components must exist and its values be valid: before, a
        # template missing a required value installed fine and then could
        # not be added in the editor.
        template.tree.validate_values(_component_registry())
    except (MCMSError, ValueError, TypeError, KeyError) as error:
        raise PluginPackageError(
            f"'templates/{name}' is not a valid MCMS template: {error}"
        ) from error


def _component_registry() -> Any:
    """The installation's components (built-in and from extensions)."""
    from django.apps import apps

    config: Any = apps.get_app_config("mcms_components")
    return config.component_registry
