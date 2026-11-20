"""Registry for active MCMS plugins."""

from mcms_core.registry import Registry

from mcms_plugins.plugin import MCMSPlugin


class PluginRegistry(Registry[MCMSPlugin]):
    """Registry containing active MCMS plugins."""

    def register(
        self,
        plugin: MCMSPlugin,
    ) -> None:
        super().register(
            str(plugin.identifier),
            plugin,
        )
