from typing import Any
from pathlib import Path

from django.apps import AppConfig

from mcms_plugins.registry import PluginRegistry
from mcms_plugins.installer import PluginInstaller
from mcms_plugins.builtin import register_builtin_plugins


class MCMSPluginsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_plugins"
    verbose_name = "MCMS Plugins"

    def __init__(self, app_name: str, app_module: Any | None) -> None:
        super().__init__(app_name, app_module)

    def ready(self) -> None:
        from mcms_plugins.manager import PluginManager

        self.plugin_manager: PluginManager = PluginManager(
            plugin_registry=PluginRegistry(),
            plugin_installer=PluginInstaller(
                Path(__file__).resolve().parent.parent / "plugins"
            ),
        )
        register_builtin_plugins(self.plugin_manager)
