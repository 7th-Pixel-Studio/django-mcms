"""Coordinating file records and stored bytes."""

from __future__ import annotations

from uuid import UUID

from mcms.files.file import File
from mcms.files.images import (
    ImageDetails,
    delete_renditions,
    image_details,
    process_image,
)
from mcms.files.repository import FileRepository
from mcms.files.storage.base import FileStorage, Readable


class FileManager:
    """Store files' bytes and their records together."""

    def __init__(self, repository: FileRepository, storage: FileStorage) -> None:
        """Create the manager for a repository and a storage."""
        self.repository = repository
        self.storage = storage

    def create(self, file: File, content: Readable) -> File:
        """
        Store the file's bytes, then its record.

        If the record cannot be stored, the bytes are deleted again.
        """
        self.storage.save(file.storage_key, content)
        try:
            # The size and smaller copies of an image (with Pillow); an image
            # that cannot be read is still stored.
            file = process_image(file, self.storage)
            return self.repository.create(file)
        except Exception:
            self.storage.delete(file.storage_key)
            delete_renditions(file, self.storage)
            raise

    def rebuild_image(self, file: File) -> File:
        """Read an image's size and make its smaller copies again; store that."""
        return self.repository.save(process_image(file, self.storage))

    def save(self, file: File) -> File:
        """Store changes to a file's details (alt text, folder, focal point)."""
        return self.repository.save(file)

    def archive(self, file: File) -> File:
        """Mark a file archived and store that."""
        file.archive()
        return self.repository.save(file)

    def delete(self, file_id: UUID) -> None:
        """
        Delete a file's record, then its bytes.

        Raises
        ------
        FileNotFoundError
            If there is no such file.
        FileStorageError
            If the bytes cannot be deleted (the record is already gone; the
            orphaned bytes are harmless and can be cleaned up later).
        """
        file = self.repository.get(file_id)
        self.repository.delete(file_id)
        self.storage.delete(file.storage_key)
        delete_renditions(file, self.storage)

    def purge(self, file: File) -> None:
        """Delete a file's bytes, then its record."""
        self.storage.delete(file.storage_key)
        delete_renditions(file, self.storage)
        self.repository.delete(file.id)

    def get_url(self, storage_key: str) -> str:
        """Return the public URL of stored bytes."""
        return self.storage.url(storage_key=storage_key)

    def image_for_url(self, url: str) -> ImageDetails | None:
        """
        Return how to show the library image at ``url``.

        ``None`` when ``url`` is not a file of the library, or not an image.
        """
        storage_key = self.storage.key_for_url(url)
        if storage_key is None:
            return None
        file = self.repository.find_by_storage_key(storage_key)
        if file is None:
            return None
        return image_details(file, lambda key: self.get_url(key))
