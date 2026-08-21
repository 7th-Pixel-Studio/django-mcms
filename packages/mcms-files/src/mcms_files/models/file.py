from django.db import models


class FileModel(models.Model):
    """
    Persistence representation of an MCMS File.

    The actual file contents are managed by FileStorage.
    """

    id = models.UUIDField(
        primary_key=True,
        editable=False,
    )

    name = models.CharField(
        max_length=255,
    )

    mime_type = models.CharField(
        max_length=255,
    )

    size = models.PositiveBigIntegerField()

    storage_key = models.CharField(
        max_length=1024,
        unique=True,
    )

    status = models.CharField(
        max_length=32,
    )

    metadata = models.JSONField(
        default=dict,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        db_table = "mcms_files"

    def __str__(self) -> str:
        return self.name