"""Storing files in a folder of the server."""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

from mcms.files.exceptions import FileStorageError
from mcms.files.storage.base import FileStorage, Readable


class LocalFileStorage(FileStorage):
    """
    File storage implementation using the local filesystem.
    """

    def __init__(
        self,
        root: Path,
        base_url: str,
    ) -> None:
        """Store files in ``root``, served at ``base_url``."""
        self.root = root
        self.base_url = base_url.rstrip("/")

    def _resolve(self, storage_key: str) -> Path:
        """Return the path of a key; refuse keys that lead outside the root."""
        path = (self.root / storage_key).resolve()

        try:
            path.relative_to(self.root.resolve())
        except ValueError as exc:
            raise FileStorageError(
                "Storage key resolves outside the storage root."
            ) from exc

        return path

    def save(
        self,
        storage_key: str,
        content: Readable,
    ) -> None:
        """Write ``content`` to the key's file, creating folders as needed."""
        path = self._resolve(storage_key)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        try:
            with path.open("wb") as destination:
                while chunk := content.read(64 * 1024):
                    destination.write(chunk)
        except OSError as exc:
            raise FileStorageError(f"Unable to save file '{storage_key}'.") from exc

    def delete(
        self,
        storage_key: str,
    ) -> None:
        """Delete the key's file, if any."""
        path = self._resolve(storage_key)

        try:
            path.unlink(missing_ok=True)
        except OSError as exc:
            raise FileStorageError(f"Unable to delete file '{storage_key}'.") from exc

    def exists(
        self,
        storage_key: str,
    ) -> bool:
        """Whether the key's file exists."""
        return self._resolve(storage_key).is_file()

    def open(
        self,
        storage_key: str,
    ) -> BinaryIO:
        """Open the key's file for reading."""
        path = self._resolve(storage_key)

        try:
            return path.open("rb")
        except OSError as exc:
            raise FileStorageError(f"Unable to open file '{storage_key}'.") from exc

    def url(
        self,
        storage_key: str,
    ) -> str:
        """Return ``base_url`` followed by the key."""
        return f"{self.base_url}/{storage_key.lstrip('/')}"
