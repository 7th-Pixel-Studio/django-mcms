"""
Exceptions raised by django-mcms rendering operations.
"""

from mcms.core.exceptions import MCMSError


# Render Errors
class RenderError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""


class RenderNodeError(RenderError):
    """
    Base exception for errors involving RenderNode instances.
    """


class RenderNodeValidationError(RenderNodeError):
    """
    Raised when a RenderNode violates one of its invariants.
    """


class InvalidComponentReferenceError(RenderNodeError):
    """
    Raised when a RenderNode references an unknown component.
    """


class RenderTreeError(RenderError):
    """
    Base exception for errors involving RenderTree instances.
    """


class InvalidRenderTreeDataError(RenderTreeError):
    """
    Raised when an invalid parent/child relationship is created.
    """


class InvalidParentError(RenderTreeError):
    """
    Raised when an invalid parent/child relationship is created.
    """


class RenderTreeValidationError(RenderTreeError):
    """
    Raised when a RenderTree violates one or more structural invariants.
    """


class RenderTreeCycleError(RenderTreeError):
    """
    Raised when an operation would introduce a cycle into a RenderTree.
    """


class RenderTreeRootError(RenderTreeError):
    """
    Raised when an operation attempts to perform an invalid operation
    involving the root node.
    """
