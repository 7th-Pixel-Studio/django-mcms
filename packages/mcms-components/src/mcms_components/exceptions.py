"""Exceptions raised by mcms_components."""
from mcms_core.exceptions import ComponentError

class ComponentAlreadyRegisteredError(ComponentError):
    """Raised when registering a component name that already exists."""

class ComponentValidationError(ComponentError):
    """Raised when a component fails validation."""

class ComponentNotFoundError(ComponentError):
    """Raised when a requested component does not exist."""
    
class ComponentTagUndefinedError(ComponentError):
    """Raised when a tag is not available in HTMLTagMap."""