"""Errors of the theme store."""

from __future__ import annotations

from mcms.core.exceptions import MCMSError


class ThemeStoreError(MCMSError):
    """The store cannot be read, or a release cannot be installed."""


class ThemePackageError(ThemeStoreError):
    """A theme package is not valid; the message says what is wrong."""


class StarterError(ThemeStoreError):
    """A starter cannot be loaded into a site; nothing was saved."""


class PluginsNeededError(ThemeStoreError):
    """
    A theme needs plugins that are not installed or not on.

    ``needs`` lists every plugin the theme needs (see
    :func:`mcms.themestore.manager.plugin_needs`); install again with
    ``with_plugins=True`` to provide the missing ones, or provide them first.
    """

    def __init__(self, message: str, needs: list[object]) -> None:
        super().__init__(message)
        self.needs = needs
