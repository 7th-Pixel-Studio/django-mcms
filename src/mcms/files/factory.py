from pathlib import Path
from uuid import uuid4

from django.core.files.uploadedfile import UploadedFile

from mcms.files.file import File


class FileFactory:
    """
    Creates File domain objects from uploaded Django files.

    The factory is responsible for translating Django's
    UploadedFile into the MCMS File domain object and generating
    system-owned values such as the storage key.

    The factory does not store the file or persist the File.
    """

    def create(
        self,
        uploaded_file: UploadedFile,
    ) -> File:
        """
        Create a File from an uploaded file.
        """

        extension = Path(
            uploaded_file.name or "",
        ).suffix.lower()

        storage_key = f"{uuid4()}{extension}"

        return File(
            name=uploaded_file.name or "",
            mime_type=uploaded_file.content_type or "",
            size=uploaded_file.size,
            storage_key=storage_key,
        )
