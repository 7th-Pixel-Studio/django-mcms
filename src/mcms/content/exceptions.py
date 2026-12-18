"""Exceptions raised by the content (fields) app."""

from mcms.core.exceptions import MCMSError


class ContentError(MCMSError):
    """Raised when something goes wrong with content fields."""


class FieldValidationError(ContentError):
    """Raised when a field value is invalid."""


class UnsupportedFieldError(ContentError):
    """Raised when a field is not supported."""
