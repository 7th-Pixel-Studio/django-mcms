"""Exceptions raised by the files app."""

from mcms.core.exceptions import MCMSError


class FileError(MCMSError):
    """Raised when something goes wrong with a file."""


class InvalidFileError(FileError):
    """Raised when a file breaks a rule (type, size, name); safe to show to users."""


class InvalidFileInfoError(InvalidFileError):
    """Raised when a File is created with invalid values (no name, negative size…)."""


class FileNotFoundError(FileError):
    """Raised when a requested file does not exist."""


class FileStorageError(FileError):
    """Raised when the file storage cannot save, open or delete a file."""
