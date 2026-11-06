"""Exceptions raised by the MCMS plugin system."""
from mcms_core.exceptions import PluginError


class PluginManifestError(PluginError):
    """Raised when a plugin manifest is invalid."""


class PluginInstallationError(PluginError):
    """Raised when plugin installation fails."""

class PluginAssetResolverError(PluginError):
    """Raised when plugin installation fails."""


class PluginAlreadyInstalledError(PluginInstallationError):
    """Raised when the same plugin version is installed."""