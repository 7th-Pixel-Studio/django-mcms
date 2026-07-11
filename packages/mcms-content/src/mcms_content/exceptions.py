from mcms_core.exceptions import ContentError

class FieldValidationError(ContentError):
    """Raised when a field value is invalid."""

class UnsupportedFieldError(ContentError):
    """Raised when a field is not supported."""