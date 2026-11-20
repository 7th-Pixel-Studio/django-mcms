from pathlib import Path

from mcms_plugins.models.plugin import PluginModel
from mcms_plugins.plugin import MCMSPlugin


def plugin_model_to_domain(plugin_model: PluginModel) -> tuple[MCMSPlugin, bool]:
    from mcms_plugins.manager import PluginManager
    from django.apps import apps

    plugin_manager: PluginManager = apps.get_app_config("mcms_plugins").plugin_manager
    plugin_installer = plugin_manager.plugin_installer
    manifest_loader = plugin_manager.manifest_loader

    plugin_path = (
        Path(plugin_installer.root) / plugin_model.identifier / plugin_model.version
    )

    return manifest_loader.load(plugin_path), plugin_model.active
