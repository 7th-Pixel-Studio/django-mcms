"""
Exceptions raised by the MCMS template system.

Template-specific exceptions live in this module so callers can
distinguish template validation failures from errors originating in
other MCMS packages.
"""

from mcms.core.exceptions import MCMSError


# Render Errors
class TemplateError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""


class TemplateValidationError(TemplateError):
    """
    Raised when a TemplateDefinition fails template-level validation.

    This exception represents invalid template metadata or structure.
    Validation errors originating from the RenderTree itself should
    continue to be handled by mcms.render.
    """
