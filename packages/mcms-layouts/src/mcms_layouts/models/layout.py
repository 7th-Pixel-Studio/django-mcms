from typing import Final

from django.db import models
import uuid

class LayoutModel(models.Model):
    id: models.UUIDField = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    identifier: models.TextField = models.TextField(unique=True)
    name: models.TextField = models.TextField()
    render_tree: models.TextField = models.TextField()

    def __str__(self):
        return self.identifier

    class Meta:
        """
        Metadata describing the Layout database table.
        """

        verbose_name = "Layout"
        verbose_name_plural = "Layouts"

        db_table: Final[str] = "mcms_layouts_layout"

        ordering: Final[tuple[str, ...]] = (
            "identifier",
        )