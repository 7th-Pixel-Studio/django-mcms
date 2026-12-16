from typing import BinaryIO
from uuid import UUID

from .file import File
from .repository import FileRepository
from .storage import FileStorage


class FileManager:
    """
    Coordinates File persistence and physical file storage.
    """

    def __init__(
        self,
        repository: FileRepository,
        storage: FileStorage,
    ) -> None:
        self.repository = repository
        self.storage = storage

    def create(
        self,
        file: File,
        content: BinaryIO,
    ) -> File:
        """
        Store the physical file and persist its metadata.
        """

        self.storage.save(
            file.storage_key,
            content,
        )

        try:
            return self.repository.create(file)
        except Exception:
            # The database operation failed after the physical
            # file was stored. Attempt to clean it up.
            self.storage.delete(file.storage_key)
            raise

    def archive(
        self,
        file: File,
    ) -> File:
        file.archive()

        return self.repository.save(file)

    def delete(
        self,
        file_id: UUID,
    ) -> None:
        """
        Delete a file from persistence and physical storage.
        """

        file = self.repository.get(file_id)

        self.repository.delete(file_id)

        try:
            self.storage.delete(file.storage_key)
        except Exception:
            # The database record has already been deleted.
            #
            # The physical file is now orphaned and should be
            # handled by a later cleanup mechanism.
            raise

    def purge(
        self,
        file: File,
    ) -> None:
        self.storage.delete(file.storage_key)
        self.repository.delete(file.id)

    def get_url(self, storage_key: str) -> str:
        return self.storage.url(storage_key=storage_key)
