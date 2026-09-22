from uuid import UUID
from django.db import transaction

from mcms_files import File, FileStatus
from mcms_files.models import FileModel
from mcms_files.exceptions import FileNotFoundError


def file_model_to_domain(
    model: FileModel,
) -> File:
    return File(
        id=model.id,
        name=model.name,
        mime_type=model.mime_type,
        size=model.size,
        storage_key=model.storage_key,
        status=FileStatus(model.status),
        metadata=model.metadata,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )

def file_domain_to_model(
    file: File,
    model: FileModel | None = None,
) -> FileModel:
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

    return model


class FileRepository:
    """
    Persistence boundary for File.
    """

    @transaction.atomic
    def create(
        self,
        file: File,
    ) -> File:
        model = file_domain_to_model(file)

        model.save()

        return file_model_to_domain(model)

    def get(
        self,
        file_id: UUID,
    ) -> File:
        try:
            model = FileModel.objects.get(
                id=file_id,
            )
        except FileModel.DoesNotExist as exc:
            raise FileNotFoundError(
                f"File '{file_id}' does not exist."
            ) from exc

        return file_model_to_domain(model)

    def save(
        self,
        file: File,
    ) -> File:
        try:
            model = FileModel.objects.get(
                id=file.id,
            )
        except FileModel.DoesNotExist as exc:
            raise FileNotFoundError(
                f"File '{file.id}' does not exist."
            ) from exc

        model = file_domain_to_model(
            file,
            model=model,
        )

        model.save()

        return file_model_to_domain(model)

    def delete(
        self,
        file_id: UUID,
    ) -> None:
        deleted, _ = FileModel.objects.filter(
            id=file_id,
        ).delete()

        if deleted == 0:
            raise FileNotFoundError(
                f"File '{file_id}' does not exist."
            )