"""Database models of the plugins app."""

from mcms.plugins.models.plugin import PluginModel, PluginVersionModel
from mcms.plugins.models.settings import PluginSettingsModel

__all__ = ["PluginModel", "PluginSettingsModel", "PluginVersionModel"]
