"""
The plugin definition: what a plugin's ``plugin.json`` declares.

A plugin is declarative: metadata, JSON templates, and JavaScript and CSS
files for the public site and for the editor. It never contains Python code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from mcms.plugins.setting_fields import PluginSetting

#: Folder of each resource list inside a plugin package.
RESOURCE_DIRECTORIES: Final[dict[str, str]] = {
    "templates": "templates",
    "js": "js",
    "css": "css",
    "editor_js": "editor/js",
    "editor_css": "editor/css",
}

#: File extensions allowed in each resource list.
RESOURCE_EXTENSIONS: Final[dict[str, tuple[str, ...]]] = {
    "templates": (".json",),
    "js": (".js", ".mjs"),
    "css": (".css",),
    "editor_js": (".js", ".mjs"),
    "editor_css": (".css",),
}

#: Resource lists used on the public site, and in the editor.
SITE_RESOURCES: Final[tuple[str, ...]] = ("js", "css")
EDITOR_RESOURCES: Final[tuple[str, ...]] = ("editor_js", "editor_css")


class PluginSource(StrEnum):
    """Where an installed plugin came from."""

    #: Ships with MCMS (``mcms/plugins/bundled``).
    BUNDLED = "bundled"
    #: A ZIP uploaded by a superuser in the admin, at their own risk.
    UPLOAD = "upload"
    #: The 7th Pixel Studio plugin store (reviewed).
    STORE = "store"


@dataclass(frozen=True, slots=True)
class MCMSPlugin:
    """
    A plugin as declared by its ``plugin.json``.

    Resource lists name files relative to their folder (see
    ``RESOURCE_DIRECTORIES``): ``"js": ["popup.js"]`` is ``js/popup.js``.
    """

    identifier: str
    name: str
    version: str
    author: str
    description: str

    #: MCMS templates (JSON), in ``templates/``.
    templates: list[str] = field(default_factory=list)
    #: Scripts and styles for the public site, in ``js/`` and ``css/``.
    js: list[str] = field(default_factory=list)
    css: list[str] = field(default_factory=list)
    #: Scripts and styles for the editor, in ``editor/js/`` and ``editor/css/``.
    editor_js: list[str] = field(default_factory=list)
    editor_css: list[str] = field(default_factory=list)

    #: Identifiers of plugins that must be active for this one to work.
    dependencies: list[str] = field(default_factory=list)

    #: Settings a superuser can change per site (``"settings"``, M13a).
    settings: tuple[PluginSetting, ...] = ()

    #: The MCMS versions it works with (``">=0.3.0"``; empty: any), 0.3.0.
    requires_mcms: str = ""

    def resources(self, kind: str) -> list[str]:
        """Return the files of one resource list (``"js"``, ``"editor_css"``…)."""
        if kind not in RESOURCE_DIRECTORIES:
            raise KeyError(kind)
        files: list[str] = getattr(self, kind)
        return files

    def resource_paths(self) -> list[str]:
        """Return every declared resource as a path inside the package."""
        return [
            f"{RESOURCE_DIRECTORIES[kind]}/{name}"
            for kind in RESOURCE_DIRECTORIES
            for name in self.resources(kind)
        ]

    @property
    def has_editor_assets(self) -> bool:
        """Whether the plugin adds scripts or styles to the editor."""
        return bool(self.editor_js or self.editor_css)
