from mcms.core.exceptions import MCMSError


# Content Errors
class ContentError(MCMSError):
    """Raised when a content cannot be loaded or initialized."""


class FieldValidationError(ContentError):
    """Raised when a field value is invalid."""


class UnsupportedFieldError(ContentError):
    """Raised when a field is not supported."""
