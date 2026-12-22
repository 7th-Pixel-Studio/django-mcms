"""What the theme store installed: one record per installed version."""

from __future__ import annotations

from typing import Any

from django.db import models

from mcms.design.models.theme import ThemeModel


class StoreThemeModel(models.Model):
    """
    A theme version installed from the store (or from a package).

    Each version is its own theme (installed beside the others), so a site
    keeps the version it uses until it switches. The package's starter is
    kept here so it can be loaded into a site later.
    """

    theme = models.OneToOneField(
        ThemeModel,
        on_delete=models.CASCADE,
        related_name="mcms_store_install",
        help_text="The theme this version was installed as.",
    )
    store_identifier = models.CharField(
        max_length=50, help_text="The theme's identifier in the store (business)."
    )
    version = models.CharField(max_length=50, help_text="The installed version.")
    repository = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="owner/name on GitHub; empty for a package installed from a file.",
    )
    commit = models.CharField(max_length=40, blank=True, default="")
    sha256 = models.CharField(max_length=64, help_text="Digest of the package's files.")
    package = models.JSONField(
        help_text="The package's starter and credits (mcms.themestore.package)."
    )
    installed_at = models.DateTimeField(auto_now_add=True)
    installed_by = models.CharField(max_length=150, blank=True, default="")

    class Meta:
        """Table, order, and each version once."""

        db_table = "mcms_themestore_install"
        verbose_name = "Store theme"
        verbose_name_plural = "Store themes"
        ordering = ("store_identifier", "-installed_at")
        constraints = [
            models.UniqueConstraint(
                fields=["store_identifier", "version"],
                name="mcms_themestore_unique_version",
            )
        ]

    def __str__(self) -> str:
        """``Business 1.0.0``."""
        name: Any = self.package.get("name") if isinstance(self.package, dict) else None
        return f"{name or self.store_identifier} {self.version}"

    @property
    def from_store(self) -> bool:
        """Whether it came from the store (else from a package file)."""
        return bool(self.repository)
