"""The database record of a file."""

from __future__ import annotations

from django.core.validators import MaxValueValidator
from django.db import models

from mcms.files.enums import FileCategory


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

    category = models.CharField(
        max_length=20,
        choices=(
            (FileCategory.IMAGE, "image"),
            (FileCategory.DOCUMENT, "document"),
            (FileCategory.VIDEO, "video"),
            (FileCategory.AUDIO, "audio"),
            (FileCategory.OTHER, "file"),
        ),
        db_index=True,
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

    alt_text = models.TextField(
        blank=True,
        default="",
        help_text=(
            "Describes an image for people who cannot see it. Used where the "
            "image is placed without alternative text of its own."
        ),
    )

    folder = models.CharField(
        max_length=255,
        blank=True,
        default="",
        db_index=True,
        help_text="Folder in the file library, e.g. blog/2026; empty for the top level.",
    )

    focal_x = models.PositiveSmallIntegerField(
        default=50,
        validators=[MaxValueValidator(100)],
        help_text="Focal point, from the left edge (0 to 100 %).",
    )

    focal_y = models.PositiveSmallIntegerField(
        default=50,
        validators=[MaxValueValidator(100)],
        help_text="Focal point, from the top edge (0 to 100 %).",
    )

    width = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Width of an image in pixels (known when Pillow is installed).",
    )

    height = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Height of an image in pixels (known when Pillow is installed).",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        """Table and names."""

        verbose_name = "File"
        verbose_name_plural = "Files"
        db_table = "mcms_files"

    def __str__(self) -> str:
        """Return the file's name."""
        return self.name
