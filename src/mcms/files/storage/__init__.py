"""Where files' bytes are kept."""

from mcms.files.storage.base import FileStorage
from mcms.files.storage.local import LocalFileStorage

__all__ = [
    "FileStorage",
    "LocalFileStorage",
]
