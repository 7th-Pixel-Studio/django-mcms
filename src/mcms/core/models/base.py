"""
Base model definitions for django-mcms.

This module contains the root abstract model from which all
framework model mixins inherit.
"""

from django.db import models


class BaseModel(models.Model):
    """
    Root abstract model for all MCMS models.

    This class intentionally provides no fields.

    It exists to provide a common inheritance point for all
    framework models and allows shared behaviour to be introduced
    in one place in the future without modifying every model.
    """

    class Meta:
        """Django model metadata."""

        abstract = True
