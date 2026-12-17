"""Registry of the plugins that ship with MCMS."""

from __future__ import annotations

from mcms.core.registry import Registry
from mcms.plugins.plugin import MCMSPlugin


class PluginRegistry(Registry[MCMSPlugin]):
    """Plugins by identifier."""

    def register(self, plugin: MCMSPlugin) -> None:  # type: ignore[override]
        """Register ``plugin`` under its identifier."""
        super().register(str(plugin.identifier), plugin)
