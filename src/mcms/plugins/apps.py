"""The ``mcms_plugins`` application."""

from __future__ import annotations

from django.apps import AppConfig


class MCMSPluginsConfig(AppConfig):
    """Plugins: the bundled ones, installed ones, and their admin."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.plugins"
    label = "mcms_plugins"
    verbose_name = "MCMS Plugins"

    def ready(self) -> None:
        """Create the plugin manager with the bundled plugins; register checks."""
        from mcms.plugins import checks  # noqa: F401  (registers the system checks)
        from mcms.plugins.builtin import register_builtin_plugins
        from mcms.plugins.manager import PluginManager
        from mcms.plugins.registry import PluginRegistry

        bundled = PluginRegistry()
        register_builtin_plugins(bundled)
        self.plugin_manager = PluginManager(bundled)
