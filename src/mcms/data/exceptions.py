"""Exceptions raised by :mod:`mcms.data`."""

from mcms.core.exceptions import MCMSError


class DataError(MCMSError):
    """Base exception for mcms.data."""


class UnsupportedDataModelError(DataError):
    """A data source was registered with an invalid model or field list."""


class RuntimeContextError(DataError):
    """A name is not available in the runtime data context, or a source failed."""


class DataExpressionError(DataError):
    """A data expression cannot be resolved or reaches something not allowed."""


class DataQueryError(DataError):
    """A data context query is malformed or cannot run."""


class UnknownDataContextTypeError(DataError):
    """A data context has a type no resolver handles."""


class DataNotFoundError(DataError):
    """
    A data context marked ``"required": true`` found nothing.

    Not contained by the renderer: the page answers 404 (a detail page whose
    record does not exist).
    """
