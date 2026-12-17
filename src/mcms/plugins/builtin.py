"""The plugins that ship with MCMS (``mcms/plugins/bundled``)."""

from __future__ import annotations

from pathlib import Path

from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.registry import PluginRegistry
from mcms.plugins.settings import BUNDLED_ROOT


def register_builtin_plugins(
    registry: PluginRegistry, root: Path = BUNDLED_ROOT
) -> None:
    """
    Register every bundled plugin found in ``root``.

    Each is in ``<root>/<identifier>/<version>/``; a bundled plugin has one
    version. A bundled plugin that is invalid is a bug in MCMS, so the error
    is raised.
    """
    loader = PluginManifestLoader()
    for plugin_directory in sorted(root.iterdir()):
        if not plugin_directory.is_dir() or plugin_directory.name.startswith(
            (".", "_")
        ):
            continue
        versions = sorted(path for path in plugin_directory.iterdir() if path.is_dir())
        if len(versions) != 1:
            raise RuntimeError(
                f"Bundled plugin {plugin_directory.name} must have exactly one version."
            )
        registry.register(loader.load(versions[0]))
