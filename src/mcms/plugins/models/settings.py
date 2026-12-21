"""The settings a site gives a plugin (M13a)."""

from __future__ import annotations

from django.contrib.sites.models import Site
from django.db import models

from mcms.core.models.fields import OrderedJSONField


class PluginSettingsModel(models.Model):
    """
    One site's values of one plugin's settings.

    Settings a site has not set use the plugin's defaults; values the plugin
    no longer declares, or no longer accepts, are ignored.
    """

    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_plugin_settings",
        help_text="The site these values are for.",
    )
    plugin = models.CharField(
        max_length=100, help_text="The plugin's identifier, e.g. cookie_consent."
    )
    values = OrderedJSONField(
        default=dict, blank=True, help_text="The values, by setting name."
    )
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.CharField(max_length=150, blank=True)

    class Meta:
        """Table and one row per site and plugin."""

        db_table = "mcms_plugins_settings"
        verbose_name = "Plugin settings"
        verbose_name_plural = "Plugin settings"
        ordering = ("plugin", "site__domain")
        constraints = [
            models.UniqueConstraint(
                fields=("site", "plugin"),
                name="mcms_plugins_settings_unique_site_plugin",
            )
        ]

    def __str__(self) -> str:
        """Return the plugin and the site."""
        return f"{self.plugin} ({self.site_id})"
