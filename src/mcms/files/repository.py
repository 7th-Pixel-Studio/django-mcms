"""Database access for files."""

from __future__ import annotations

from uuid import UUID

from django.db import transaction

from mcms.files.enums import FileStatus
from mcms.files.exceptions import FileNotFoundError
from mcms.files.file import File
from mcms.files.models.file import FileModel


def file_model_to_domain(model: FileModel) -> File:
    """Return the File stored in ``model``."""
    return File(
        id=model.id,
        name=model.name,
        mime_type=model.mime_type,
        size=model.size,
        storage_key=model.storage_key,
        status=FileStatus(model.status),
        metadata=model.metadata,
        alt_text=model.alt_text,
        folder=model.folder,
        focal_x=model.focal_x,
        focal_y=model.focal_y,
        width=model.width,
        height=model.height,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def file_domain_to_model(file: File, model: FileModel | None = None) -> FileModel:
    """Copy a File onto ``model`` (a new, unsaved model if none is given)."""
    if model is None:
        model = FileModel(
            id=file.id,
        )

    model.name = file.name
    model.mime_type = file.mime_type
    model.size = file.size
    model.storage_key = file.storage_key
    model.status = file.status.value
    model.metadata = file.metadata
    model.category = file.category
    model.alt_text = file.alt_text
    model.folder = file.folder
    model.focal_x = file.focal_x
    model.focal_y = file.focal_y
    model.width = file.width
    model.height = file.height

    return model


class FileRepository:
    """
    Persistence boundary for File.
    """

    @transaction.atomic
    def create(self, file: File) -> File:
        """Store a new file record."""
        model = file_domain_to_model(file)

        model.save()

        return file_model_to_domain(model)

    def get(self, file_id: UUID) -> File:
        """Return a file; raise FileNotFoundError if there is none."""
        try:
            model = FileModel.objects.get(
                id=file_id,
            )
        except FileModel.DoesNotExist as exc:
            raise FileNotFoundError(f"File '{file_id}' does not exist.") from exc

        return file_model_to_domain(model)

    def find_by_storage_key(self, storage_key: str) -> File | None:
        """Return the file stored under ``storage_key``, or ``None``."""
        model = FileModel.objects.filter(storage_key=storage_key).first()
        return file_model_to_domain(model) if model is not None else None

    def save(self, file: File) -> File:
        """Store changes to an existing file; raise FileNotFoundError if missing."""
        try:
            model = FileModel.objects.get(
                id=file.id,
            )
        except FileModel.DoesNotExist as exc:
            raise FileNotFoundError(f"File '{file.id}' does not exist.") from exc

        model = file_domain_to_model(
            file,
            model=model,
        )

        model.save()

        return file_model_to_domain(model)

    def delete(self, file_id: UUID) -> None:
        """Delete a file record; raise FileNotFoundError if there is none."""
        deleted, _ = FileModel.objects.filter(
            id=file_id,
        ).delete()

        if deleted == 0:
            raise FileNotFoundError(f"File '{file_id}' does not exist.")
