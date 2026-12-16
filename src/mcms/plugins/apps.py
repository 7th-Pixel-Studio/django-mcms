from pathlib import Path
from typing import Any

from django.apps import AppConfig

from mcms.plugins.builtin import register_builtin_plugins
from mcms.plugins.installer import PluginInstaller
from mcms.plugins.registry import PluginRegistry


class MCMSPluginsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.plugins"
    label = "mcms_plugins"
    verbose_name = "MCMS Plugins"

    def __init__(self, app_name: str, app_module: Any | None) -> None:
        super().__init__(app_name, app_module)

    def ready(self) -> None:
        from mcms.plugins.manager import PluginManager

        self.plugin_manager: PluginManager = PluginManager(
            plugin_registry=PluginRegistry(),
            plugin_installer=PluginInstaller(
                # Plugins that ship with MCMS live in mcms/plugins/bundled/.
                Path(__file__).resolve().parent / "bundled"
            ),
        )
        register_builtin_plugins(self.plugin_manager)
