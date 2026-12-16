from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.registry import PluginRegistry


def register_builtin_plugins(plugin_manager):

    manifest_loader: PluginManifestLoader = (
        plugin_manager.plugin_installer.manifest_loader
    )
    plugin_registry: PluginRegistry = plugin_manager.plugin_registry

    popup_plugin = manifest_loader.load(
        plugin_manager.root_plugin_dir / "mcms_popup" / "1.0.0"
    )
    form_plugin = manifest_loader.load(
        plugin_manager.root_plugin_dir / "mcms_form" / "1.0.0"
    )
    navigation_plugin = manifest_loader.load(
        plugin_manager.root_plugin_dir / "mcms_navigation" / "1.0.0"
    )

    plugin_registry.register(popup_plugin)
    plugin_registry.register(form_plugin)
    plugin_registry.register(navigation_plugin)
