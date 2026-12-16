from abc import ABC, abstractmethod
from typing import BinaryIO


class FileStorage(ABC):
    """
    Abstract storage backend for MCMS files.
    """

    @abstractmethod
    def save(
        self,
        storage_key: str,
        content: BinaryIO,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def delete(
        self,
        storage_key: str,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def exists(
        self,
        storage_key: str,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def open(
        self,
        storage_key: str,
    ) -> BinaryIO:
        raise NotImplementedError

    @abstractmethod
    def url(
        self,
        storage_key: str,
    ) -> str:
        raise NotImplementedError
