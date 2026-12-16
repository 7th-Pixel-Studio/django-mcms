import uuid
from typing import Final

from django.contrib.sites.models import Site
from django.db import models


class LayoutModel(models.Model):
    id: models.UUIDField = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique id for this layout.",
    )
    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_layouts",
        help_text="The site this layout belongs to.",
    )
    identifier: models.CharField = models.CharField(
        max_length=100,
        help_text="Identifier for this layout, unique within its site.",
    )
    name: models.CharField = models.CharField(
        max_length=255, help_text="Display name for this layout."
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

        ordering: Final[tuple[str, ...]] = ("site", "identifier")
        constraints = [
            models.UniqueConstraint(
                fields=["site", "identifier"],
                name="mcms_layouts_unique_identifier_per_site",
            ),
        ]
