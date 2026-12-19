"""Exceptions raised by ``mcms.sites``."""

from __future__ import annotations

from mcms.core.exceptions import MCMSError


class SiteError(MCMSError):
    """Raised when MCMS cannot tell which site something belongs to."""
