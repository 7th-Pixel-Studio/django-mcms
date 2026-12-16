"""
Timestamp model mixins.
"""

from django.db import models

from .base import BaseModel


class TimestampedModel(BaseModel):
    """
    Automatically tracks creation and modification timestamps.
    """

    created_at: models.DateTimeField = models.DateTimeField(
        auto_now_add=True,
        help_text="The date and time this record was created.",
    )

    updated_at: models.DateTimeField = models.DateTimeField(
        auto_now=True,
        help_text="The date and time this record was last modified.",
    )

    class Meta:
        abstract = True
