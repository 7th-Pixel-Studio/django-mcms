from mcms_core.exceptions import PageError

class PageValidationError(PageError):
    """
    Raised when an MCMS Page violates one or more domain invariants.
    """

class PageRepositoryError(PageError):
    """
    Raised when an MCMS Repository fails in creating or editing Pages and PageVersions
    """

class PageSerializationError(PageError):
    """
    Raised when a Page cannot be serialized or deserialized.
    """

class InvalidPageStateTransition(PageError):
    """
    Raised when an invalid page lifecycle transition is attempted.
    """