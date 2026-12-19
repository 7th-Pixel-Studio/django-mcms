"""
UUID model mixin.
"""

import uuid

from django.db import models

from .base import BaseModel


class UUIDModel(BaseModel):
    """
    Adds a UUID primary key.

    This mixin should be used whenever a globally unique identifier
    is preferred over Django's default auto-incrementing integer.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    class Meta:
        """Abstract: adds fields to the models that inherit it."""

        abstract = True
