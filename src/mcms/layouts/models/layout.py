"""The database record of a layout."""

from __future__ import annotations

import uuid

from django.contrib.sites.models import Site
from django.db import models

from mcms.core.models.fields import OrderedJSONField


class LayoutModel(models.Model):
    """A layout of a site: its name, identifier and serialized tree."""

    id = models.UUIDField(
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
    identifier = models.CharField(
        max_length=100,
        help_text="Identifier for this layout, unique within its site.",
    )
    name = models.CharField(max_length=255, help_text="Display name for this layout.")
    render_tree = OrderedJSONField(
        help_text="Serialized RenderTree representing this layout."
    )

    class Meta:
        """Table, ordering and one identifier per site."""

        verbose_name = "Layout"
        verbose_name_plural = "Layouts"
        db_table = "mcms_layouts_layout"
        ordering = ("site", "identifier")
        constraints = [
            models.UniqueConstraint(
                fields=["site", "identifier"],
                name="mcms_layouts_unique_identifier_per_site",
            ),
        ]

    def __str__(self) -> str:
        """Return the identifier."""
        return self.identifier
