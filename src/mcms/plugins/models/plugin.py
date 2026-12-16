import uuid
from typing import Final

from django.db import models


class PluginModel(models.Model):
    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    identifier: models.TextField = models.TextField(unique=True)
    name: models.TextField = models.TextField()
    version: models.TextField = models.TextField()
    author: models.TextField = models.TextField()
    description: models.TextField = models.TextField()
    active: models.BooleanField = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        """
        Metadata describing the Plugin database table.
        """

        verbose_name = "Plugin"
        verbose_name_plural = "Plugins"

        db_table: Final[str] = "mcms_plugins_plugin"

        ordering: Final[tuple[str, ...]] = ("identifier",)
