from pathlib import Path

from mcms_plugins.models.plugin import PluginModel
from mcms_plugins.plugin import MCMSPlugin
from mcms_plugins.manifest import PluginManifestLoader
from mcms_plugins.installer import PluginInstaller

def plugin_model_to_domain(
        plugin_model: PluginModel
) -> tuple[MCMSPlugin, bool]:
    manifest_loader: PluginManifestLoader = PluginManifestLoader()

    from django.apps import apps
    plugin_installer: PluginInstaller = apps.get_app_config("mcms_plugins").plugin_installer

    return (manifest_loader.load(Path(plugin_installer.root) / plugin_model.identifier), plugin_model.active )