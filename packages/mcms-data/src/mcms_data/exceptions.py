from mcms_core.exceptions import MCMSError

class DataError(MCMSError):
    """
    Base exception for mcms_data.
    """

class UnsupportedDataModelError(MCMSError):
    """
    Raised when DataModel is Invalid
    """

class RuntimeContextError(MCMSError):
    """
    Raised when Runtime Context Encounters an Error
    """

class DataExpressionError(MCMSError):
    """
    Raised when Data Expression Encounters an Error
    """