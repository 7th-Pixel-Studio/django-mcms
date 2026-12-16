from mcms.core.exceptions import MCMSError


class DataError(MCMSError):
    """
    Base exception for mcms.data.
    """


class UnsupportedDataModelError(DataError):
    """
    Raised when DataModel is Invalid
    """


class RuntimeContextError(DataError):
    """
    Raised when Runtime Context Encounters an Error
    """


class DataExpressionError(DataError):
    """
    Raised when Data Expression Encounters an Error
    """
