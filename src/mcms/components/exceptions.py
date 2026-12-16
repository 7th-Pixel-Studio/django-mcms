"""Exceptions raised by mcms.components."""

from mcms.core.exceptions import MCMSError


# Components Errors
class ComponentError(MCMSError):
    """Raised when a component cannot be loaded or initialized."""


class ComponentAlreadyRegisteredError(ComponentError):
    """Raised when registering a component name that already exists."""


class ComponentValidationError(ComponentError):
    """Raised when a component fails validation."""


class ComponentNotFoundError(ComponentError):
    """Raised when a requested component does not exist."""


class ComponentTagUndefinedError(ComponentError):
    """Raised when a tag is not available in HTMLTagMap."""
