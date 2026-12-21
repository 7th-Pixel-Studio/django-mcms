"""The database record of a shared section."""

from __future__ import annotations

import uuid

from django.contrib.sites.models import Site
from django.core.validators import RegexValidator
from django.db import models

from mcms.core.models.fields import OrderedJSONField

#: A section's identifier: lowercase letters and digits, words joined by dashes.
IDENTIFIER_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class SharedSectionModel(models.Model):
    """A shared section of a site: its draft and its published tree."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_shared_sections",
        help_text="The site this section belongs to; only its pages can place it.",
    )
    identifier = models.CharField(
        max_length=100,
        validators=[
            RegexValidator(
                IDENTIFIER_PATTERN,
                "Use lowercase letters and digits, with dashes between words "
                "(newsletter-signup).",
            )
        ],
        help_text=(
            "How elements name the section, e.g. newsletter-signup. Unique "
            "within the site; it cannot be changed later."
        ),
    )
    name = models.CharField(max_length=255, help_text="Display name.")
    draft_tree = OrderedJSONField(
        help_text="The section's tree as the editor last saved it."
    )
    published_tree = OrderedJSONField(
        null=True,
        blank=True,
        help_text="The tree pages show; empty until the section is published.",
    )
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Table, order and one identifier per site."""

        verbose_name = "Shared section"
        verbose_name_plural = "Shared sections"
        db_table = "mcms_sections_shared_section"
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("site", "identifier"),
                name="mcms_sections_unique_identifier_per_site",
            )
        ]

    def __str__(self) -> str:
        """Return the name."""
        return self.name
