from pathlib import Path

from mcms.plugins.models.plugin import PluginModel
from mcms.plugins.plugin import MCMSPlugin


def plugin_model_to_domain(plugin_model: PluginModel) -> tuple[MCMSPlugin, bool]:
    from django.apps import apps

    from mcms.plugins.manager import PluginManager

    plugin_manager: PluginManager = apps.get_app_config("mcms_plugins").plugin_manager
    plugin_installer = plugin_manager.plugin_installer
    manifest_loader = plugin_manager.manifest_loader

    plugin_path = (
        Path(plugin_installer.root) / plugin_model.identifier / plugin_model.version
    )

    return manifest_loader.load(plugin_path), plugin_model.active
