from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import BinaryIO


class FileStorage(ABC):
    """
    Abstract base class for physical file storage.

    Implementations are responsible for storing and retrieving
    the actual bytes represented by a File.
    """

    @abstractmethod
    def save(
        self,
        storage_key: str,
        content: BinaryIO,
    ) -> None:
        """
        Store file content under the given storage key.
        """
        raise NotImplementedError

    @abstractmethod
    def delete(
        self,
        storage_key: str,
    ) -> None:
        """
        Delete the file identified by the storage key.
        """
        raise NotImplementedError

    @abstractmethod
    def exists(
        self,
        storage_key: str,
    ) -> bool:
        """
        Determine whether a file exists at the storage key.
        """
        raise NotImplementedError

    @abstractmethod
    def open(
        self,
        storage_key: str,
    ) -> BinaryIO:
        """
        Open a stored file for reading.
        """
        raise NotImplementedError

    @abstractmethod
    def url(
        self,
        storage_key: str,
    ) -> str:
        """
        Return the externally accessible URL for the stored file.
        """
        raise NotImplementedError
