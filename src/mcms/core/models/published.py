"""
Publishing model mixins.
"""

from django.db import models

from .base import BaseModel


class PublishedModel(BaseModel):
    """
    Adds publication metadata.
    """

    is_published = models.BooleanField(
        default=False,
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    unpublished_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        """Abstract: adds fields to the models that inherit it."""

        abstract = True
