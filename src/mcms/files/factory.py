"""Creating File objects from uploads."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import uuid4

from django.core.files.uploadedfile import UploadedFile

from mcms.files.file import File
from mcms.files.validation import mime_type_for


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
        uploaded_file: UploadedFile[Any],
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
            # Decided from the extension; the browser-sent type is not trusted.
            mime_type=mime_type_for(uploaded_file.name or ""),
            size=uploaded_file.size or 0,
            storage_key=storage_key,
        )
