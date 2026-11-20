from mcms_core.exceptions import MCMSError


class MCMSLayoutError(MCMSError):
    """Raised when an MCMSLayout Error occurs"""


class LayoutRepositoryError(MCMSLayoutError):
    """Raised when repository exceptions occur"""


class LayoutManagerError(MCMSLayoutError):
    """Raised when repository exceptions occur"""
