from mcms_core.exceptions import DesignSystemError

class DesignValidationError(DesignSystemError):
    """Raised when a design value is invalid."""

class ThemeRepositoryError(DesignSystemError):
    """Raised when repository function fail"""