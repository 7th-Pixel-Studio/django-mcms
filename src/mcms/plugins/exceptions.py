"""Exceptions raised by the MCMS plugin system."""

from mcms.core.exceptions import MCMSError


class PluginError(MCMSError):
    """Raised when something goes wrong with a plugin."""


class PluginManifestError(PluginError):
    """Raised when a plugin's ``plugin.json`` is invalid."""


class PluginInstallationError(PluginError):
    """Raised when a plugin cannot be installed (nothing is installed)."""


class PluginPackageError(PluginInstallationError):
    """Raised when a package holds files it may not (undeclared, code, bad data)."""


class PluginAlreadyInstalledError(PluginInstallationError):
    """Raised when the plugin (or this version of it) is already installed."""


class PluginNotFoundError(PluginError):
    """Raised when no installed plugin has the identifier."""


class PluginDependencyError(PluginError):
    """Raised when activating, deactivating or removing would break a dependency."""


class PluginsNotConfiguredError(PluginError):
    """Raised when plugins cannot be installed because ``MCMS_PLUGINS_ROOT`` is unset."""


class PluginStoreError(PluginError):
    """Raised when the store cannot be read, or a release does not match it."""
