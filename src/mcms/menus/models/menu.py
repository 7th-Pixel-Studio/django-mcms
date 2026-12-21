"""The database record of a menu."""

from __future__ import annotations

import uuid

from django.contrib.sites.models import Site
from django.core.validators import RegexValidator
from django.db import models

from mcms.core.models.fields import OrderedJSONField

#: A menu's identifier: lowercase letters and digits, words joined by dashes.
IDENTIFIER_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class MenuModel(models.Model):
    """A menu of a site: its name, identifier and links."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_menus",
        help_text="The site this menu belongs to; its links may lead to its pages.",
    )
    identifier = models.CharField(
        max_length=100,
        validators=[
            RegexValidator(
                IDENTIFIER_PATTERN,
                "Use lowercase letters and digits, with dashes between words "
                "(main, footer-links).",
            )
        ],
        help_text=(
            "How menu elements name the menu, e.g. main. Unique within the "
            "site; it cannot be changed later."
        ),
    )
    name = models.CharField(max_length=255, help_text="Display name.")
    items = OrderedJSONField(
        default=list,
        blank=True,
        help_text="The links, in order, each with its links inside (mcms.menus.items).",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Table, order and one identifier per site."""

        verbose_name = "Menu"
        verbose_name_plural = "Menus"
        db_table = "mcms_menus_menu"
        ordering = ("name",)
        constraints = [
            models.UniqueConstraint(
                fields=("site", "identifier"),
                name="mcms_menus_unique_identifier_per_site",
            )
        ]

    def __str__(self) -> str:
        """Return the name."""
        return self.name
