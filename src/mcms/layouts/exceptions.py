"""Exceptions raised by the layouts app."""

from mcms.core.exceptions import MCMSError


class MCMSLayoutError(MCMSError):
    """Raised when something goes wrong with a layout."""


class LayoutRepositoryError(MCMSLayoutError):
    """Raised when a layout cannot be stored or read."""


class LayoutManagerError(MCMSLayoutError):
    """Raised when a layout cannot be created, found, updated or joined to a page."""


class LayoutContentMissingError(LayoutManagerError):
    """Raised when a layout has no node for the page content (``layout-content``)."""
