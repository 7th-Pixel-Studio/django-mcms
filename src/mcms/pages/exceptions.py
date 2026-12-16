from mcms.core.exceptions import MCMSError


# Page Errors
class PageError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""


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
