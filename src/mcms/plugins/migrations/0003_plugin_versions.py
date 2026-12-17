"""Versions of installed plugins, for updates and rollback (M6c)."""

import uuid

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


def record_current_versions(apps, schema_editor):
    """Give every installed plugin a history row for its current version."""
    plugin_model = apps.get_model("mcms_plugins", "PluginModel")
    version_model = apps.get_model("mcms_plugins", "PluginVersionModel")
    for plugin in plugin_model.objects.all():
        version_model.objects.get_or_create(
            plugin=plugin,
            version=plugin.version,
            defaults={
                "source": plugin.source,
                "reviewed": plugin.reviewed,
                "checksum": plugin.checksum,
                "installed_at": plugin.installed_at,
                "installed_by": plugin.installed_by,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("mcms_plugins", "0002_plugin_source_and_review"),
    ]

    operations = [
        migrations.CreateModel(
            name="PluginVersionModel",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("version", models.TextField()),
                (
                    "source",
                    models.CharField(
                        choices=[
                            ("upload", "Uploaded ZIP (not reviewed)"),
                            ("store", "Plugin store"),
                        ],
                        default="upload",
                        max_length=20,
                    ),
                ),
                ("reviewed", models.BooleanField(default=False)),
                ("checksum", models.CharField(blank=True, max_length=64)),
                ("installed_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("installed_by", models.CharField(blank=True, max_length=150)),
                (
                    "files_kept",
                    models.BooleanField(
                        default=True,
                        help_text="Whether its files are still there (for rolling back).",
                    ),
                ),
                (
                    "plugin",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="versions",
                        to="mcms_plugins.pluginmodel",
                    ),
                ),
            ],
            options={
                "verbose_name": "Plugin version",
                "verbose_name_plural": "Plugin versions",
                "db_table": "mcms_plugins_version",
                "ordering": ("-installed_at",),
                "constraints": [
                    models.UniqueConstraint(
                        fields=("plugin", "version"), name="mcms_plugins_version_unique"
                    )
                ],
            },
        ),
        migrations.RunPython(record_current_versions, migrations.RunPython.noop),
    ]
