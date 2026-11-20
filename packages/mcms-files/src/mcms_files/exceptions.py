from mcms_core.exceptions import MCMSError


class FileError(MCMSError):
    """
    Base exception for mcms_files.
    """


class InvalidFileInfoError(MCMSError):
    """
    Raised when a File has wrong file parameters.
    """


class InvalidFileError(FileError):
    """
    Raised when a File violates domain constraints.
    """


class FileNotFoundError(FileError):
    """
    Raised when a requested file does not exist.
    """


class FileStorageError(FileError):
    """
    Raised when an operation against file storage fails.
    """
