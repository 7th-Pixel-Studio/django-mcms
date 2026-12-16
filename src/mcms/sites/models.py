"""
MCMS settings stored per site.

A :class:`SiteSettings` row is optional: a site without one uses the globally
active theme and can be edited only by superusers.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib.sites.models import Site
from django.db import models


class SiteSettings(models.Model):
    """
    The theme and editors of one site.

    Attributes
    ----------
    site:
        The Django site these settings belong to.
    theme:
        The theme the site uses. Empty means the theme marked active for the
        whole installation (or MCMS's bundled default theme).
    editors:
        Users who may edit this site's pages and layouts. They must also be
        MCMS editors (staff in the "MCMS Editors" group); superusers may edit
        every site without being listed.
    """

    site = models.OneToOneField(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_settings",
        help_text="The site these settings belong to.",
    )
    theme = models.ForeignKey(
        "mcms_design.ThemeModel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="mcms_sites",
        help_text="Theme for this site. Leave empty to use the active theme.",
    )
    editors = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="mcms_sites",
        help_text="Editors who may change this site's pages and layouts.",
    )

    class Meta:
        """Admin names for the model."""

        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self) -> str:
        """Return the site's domain."""
        return str(self.site.domain)
