"""Redirects from old page paths, per site."""

from __future__ import annotations

from django.contrib.sites.models import Site
from django.db import models


class RedirectModel(models.Model):
    """
    Send visitors of ``old_path`` to ``new_path`` on the same site.

    Created automatically when a page's path changes, and editable in the admin.
    """

    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_redirects",
        help_text="The site this redirect belongs to.",
    )
    old_path = models.CharField(
        max_length=512, help_text="Path that is redirected, e.g. /old-about/."
    )
    new_path = models.CharField(
        max_length=512,
        help_text="Where visitors are sent: a path on this site, or a full URL.",
    )
    permanent = models.BooleanField(
        default=True,
        help_text="Permanent (301) tells search engines the page moved for good.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Table, ordering and uniqueness."""

        db_table = "mcms_pages_redirect"
        verbose_name = "Redirect"
        verbose_name_plural = "Redirects"
        ordering = ("site", "old_path")
        constraints = [
            models.UniqueConstraint(
                fields=["site", "old_path"], name="mcms_pages_unique_redirect_per_site"
            ),
        ]

    def __str__(self) -> str:
        """Return ``old → new``."""
        return f"{self.old_path} → {self.new_path}"
