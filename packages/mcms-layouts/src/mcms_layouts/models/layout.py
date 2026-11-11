from typing import Final

from django.db import models
import uuid

class LayoutModel(models.Model):
    id: models.UUIDField = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique id for this layout."
    )
    identifier: models.CharField = models.CharField(
        unique=True,
        max_length=100,
        help_text="Custom Unique identifier for this layout."
    )
    name: models.CharField = models.CharField(
        max_length=255,
        help_text="Display name for this layout."
    )
    render_tree: models.JSONField = models.JSONField(
        help_text="Serialized RenderTree representing this layout."
    )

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