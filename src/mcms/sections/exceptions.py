"""Exceptions raised by shared sections."""

from mcms.core.exceptions import MCMSError


class SectionError(MCMSError):
    """Raised when a shared section cannot be created, changed or deleted."""


class SectionNotFoundError(SectionError):
    """Raised when a requested shared section does not exist."""
