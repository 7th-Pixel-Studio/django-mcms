"""
Publishing model mixins.
"""

from django.db import models

from .base import BaseModel


class PublishedModel(BaseModel):
    """
    Adds publication metadata.
    """

    is_published: models.BooleanField = models.BooleanField(
        default=False,
    )

    published_at: models.DateTimeField = models.DateTimeField(
        null=True,
        blank=True,
    )

    unpublished_at: models.DateTimeField = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        abstract = True
