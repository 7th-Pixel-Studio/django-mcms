"""
Ordering model mixin.
"""

from django.db import models

from .base import BaseModel


class OrderedModel(BaseModel):
    """
    Adds a sortable integer field.
    """

    order: models.PositiveIntegerField = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Defines the display order.",
    )

    class Meta:
        abstract = True
