"""The database record of an installed plugin."""

from __future__ import annotations

import uuid
from typing import Final

from django.db import models
from django.utils import timezone

#: Values of :attr:`PluginModel.source` (see ``mcms.plugins.plugin.PluginSource``).
SOURCE_CHOICES: Final[list[tuple[str, str]]] = [
    ("upload", "Uploaded ZIP (not reviewed)"),
    ("store", "Plugin store"),
]


class PluginModel(models.Model):
    """
    A plugin installed in ``MCMS_PLUGINS_ROOT``.

    The plugin's files are in ``<root>/<identifier>/<version>/``; this record
    says where it came from and whether it is in use. Plugins that ship with
    MCMS have no record: they are always on.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    identifier = models.TextField(unique=True)
    name = models.TextField()
    version = models.TextField()
    author = models.TextField()
    description = models.TextField()
    active = models.BooleanField(
        default=False,
        help_text="Active plugins add their scripts and styles to the site.",
    )
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="upload")
    reviewed = models.BooleanField(
        default=False,
        help_text="Reviewed by 7th Pixel Studio (plugins from the store).",
    )
    editor_assets_allowed = models.BooleanField(
        "Allow editor scripts",
        default=False,
        help_text=(
            "Load this plugin's scripts and styles in the editor. Reviewed "
            "plugins always may; for an unreviewed plugin, allow it only if you "
            "trust its author: editor scripts run with your admin session."
        ),
    )
    checksum = models.CharField(
        max_length=64,
        blank=True,
        help_text="SHA-256 of the installed files.",
    )
    installed_at = models.DateTimeField(default=timezone.now)
    installed_by = models.CharField(max_length=150, blank=True)

    class Meta:
        """Table and ordering of installed plugins."""

        verbose_name = "Plugin"
        verbose_name_plural = "Plugins"
        db_table = "mcms_plugins_plugin"
        ordering = ("identifier",)

    def __str__(self) -> str:
        """Return the plugin's name and version."""
        return f"{self.name} {self.version}"


class PluginVersionModel(models.Model):
    """
    One version of an installed plugin: its history, and the versions kept
    on disk for rolling back.

    The plugin's current version is :attr:`PluginModel.version`. The newest
    versions keep their files (``files_kept``); older ones are removed.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plugin = models.ForeignKey(
        PluginModel, on_delete=models.CASCADE, related_name="versions"
    )
    version = models.TextField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="upload")
    reviewed = models.BooleanField(default=False)
    checksum = models.CharField(max_length=64, blank=True)
    installed_at = models.DateTimeField(default=timezone.now)
    installed_by = models.CharField(max_length=150, blank=True)
    files_kept = models.BooleanField(
        default=True, help_text="Whether its files are still there (for rolling back)."
    )

    class Meta:
        """Table, ordering (newest first) and one row per version."""

        verbose_name = "Plugin version"
        verbose_name_plural = "Plugin versions"
        db_table = "mcms_plugins_version"
        ordering = ("-installed_at",)
        constraints = [
            models.UniqueConstraint(
                fields=["plugin", "version"], name="mcms_plugins_version_unique"
            )
        ]

    def __str__(self) -> str:
        """Return the plugin and version."""
        return f"{self.plugin_id} {self.version}"
