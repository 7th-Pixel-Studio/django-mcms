from mcms_core.exceptions import MCMSError


# Design System Errors
class DesignSystemError(MCMSError):
    """Raised when a content cannot be loaded or initialized."""


class DesignValidationError(DesignSystemError):
    """Raised when a design value is invalid."""


class ThemeRepositoryError(DesignSystemError):
    """Raised when repository function fail"""
