from typing import Any
from pathlib import Path

from django.apps import AppConfig

from mcms_plugins.registry import PluginRegistry
from mcms_plugins.installer import PluginInstaller
from mcms_plugins.builtin import register_builtin_plugins

class MCMSPluginsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_plugins"

    def __init__(self, app_name: str, app_module: Any | None) -> None:
        super().__init__(app_name, app_module)

        self.plugin_registry: PluginRegistry = PluginRegistry()
        self.plugin_installer: PluginInstaller = PluginInstaller(Path(__file__).resolve().parent.parent / "plugins")

    def ready(self) -> None:
        register_builtin_plugins(self.plugin_registry, self.plugin_installer)