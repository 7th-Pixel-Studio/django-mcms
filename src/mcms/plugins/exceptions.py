"""Exceptions raised by the MCMS plugin system."""

from mcms.core.exceptions import MCMSError


# Plugin Errors
class PluginError(MCMSError):
    """Raised when an error occurss at plugin-level"""


class PluginManifestError(PluginError):
    """Raised when a plugin manifest is invalid."""


class PluginInstallationError(PluginError):
    """Raised when plugin installation fails."""


class PluginAssetResolverError(PluginError):
    """Raised when plugin installation fails."""


class PluginAlreadyInstalledError(PluginInstallationError):
    """Raised when the same plugin version is installed."""
