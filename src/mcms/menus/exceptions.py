"""Exceptions raised by menus."""

from mcms.core.exceptions import MCMSError


class MenuError(MCMSError):
    """Raised when a menu's links are not valid; the message says why."""
