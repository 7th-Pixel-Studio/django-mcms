from mcms_plugins.installer import PluginInstaller
from mcms_plugins.registry import PluginRegistry
from mcms_plugins.manifest import PluginManifestLoader

def register_builtin_plugins(registry: PluginRegistry, plugin_installer: PluginInstaller):

    manifest_loader: PluginManifestLoader = PluginManifestLoader()

    popup_plugin = manifest_loader.load(plugin_installer.root / "mcms_popup" / "1.0.0")
    form_plugin = manifest_loader.load(plugin_installer.root / "mcms_form" / "1.0.0")
    navigation_plugin = manifest_loader.load(plugin_installer.root / "mcms_navigation" / "1.0.0")

    registry.register(popup_plugin)
    registry.register(form_plugin)
    registry.register(navigation_plugin)