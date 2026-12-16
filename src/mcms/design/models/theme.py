import uuid
from typing import Final

from django.db import models


class ThemeModel(models.Model):
    # default=uuid.uuid4 (the function, not uuid.uuid4()): called once per row.
    # With the parentheses every theme got the same id, generated at import time.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    identifier: models.TextField = models.TextField(unique=True)
    name: models.TextField = models.TextField()
    description: models.TextField = models.TextField()
    version: models.TextField = models.TextField()
    author: models.TextField = models.TextField()

    breakpoints: models.JSONField = models.JSONField()
    tokens: models.JSONField = models.JSONField()
    styles: models.JSONField = models.JSONField()
    metadata: models.JSONField = models.JSONField()

    effects: models.JSONField = models.JSONField(null=True)
    animations: models.JSONField = models.JSONField(null=True)
    metadata: models.JSONField = models.JSONField()

    active: models.BooleanField = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which the page was created.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp at which the page was last modified.",
    )

    deleted_at = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        help_text="Timestamp at which the page was last modified.",
    )

    def __str__(self):
        return self.identifier

    class Meta:
        verbose_name = "Theme"
        verbose_name_plural = "Themes"

        db_table: Final[str] = "mcms_design_theme"
