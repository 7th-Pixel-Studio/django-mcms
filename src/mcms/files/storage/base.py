"""The interface of file storages."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, BinaryIO, Protocol


class Readable(Protocol):
    """Something whose bytes can be read in chunks (a file, an upload…)."""

    def read(self, size: int = -1, /) -> Any:
        """Return up to ``size`` bytes (all with -1); ``b""`` at the end."""
        ...


class FileStorage(ABC):
    """Keeps files' bytes under storage keys, and gives their public URLs."""

    @abstractmethod
    def save(self, storage_key: str, content: Readable) -> None:
        """Store ``content`` under ``storage_key`` (replacing what was there)."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, storage_key: str) -> None:
        """Delete the bytes under ``storage_key`` (nothing if there are none)."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Whether bytes are stored under ``storage_key``."""
        raise NotImplementedError

    @abstractmethod
    def open(self, storage_key: str) -> BinaryIO:
        """Open the bytes under ``storage_key`` for reading."""
        raise NotImplementedError

    @abstractmethod
    def url(self, storage_key: str) -> str:
        """Return the public URL of the bytes under ``storage_key``."""
        raise NotImplementedError

    def key_for_url(self, url: str) -> str | None:
        """
        Return the storage key whose URL is ``url``, or ``None`` if it is not one.

        Used to find the file behind an image placed on a page. Storages that
        cannot tell return ``None`` (the default).
        """
        return None
