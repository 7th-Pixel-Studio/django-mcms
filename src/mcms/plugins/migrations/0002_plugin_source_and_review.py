"""Where an installed plugin came from, whether it is reviewed, and its checksum (M6a)."""

import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("mcms_plugins", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="pluginmodel",
            name="source",
            field=models.CharField(
                choices=[("upload", "Uploaded ZIP (not reviewed)"), ("store", "Plugin store")],
                default="upload",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="pluginmodel",
            name="reviewed",
            field=models.BooleanField(
                default=False,
                help_text="Reviewed by 7th Pixel Studio (plugins from the store).",
            ),
        ),
        migrations.AddField(
            model_name="pluginmodel",
            name="editor_assets_allowed",
            field=models.BooleanField(
                default=False,
                help_text=(
                    "Load this plugin's scripts and styles in the editor. Reviewed "
                    "plugins always may; for an unreviewed plugin, allow it only if you "
                    "trust its author: editor scripts run with your admin session."
                ),
                verbose_name="Allow editor scripts",
            ),
        ),
        migrations.AddField(
            model_name="pluginmodel",
            name="checksum",
            field=models.CharField(
                blank=True, help_text="SHA-256 of the installed files.", max_length=64
            ),
        ),
        migrations.AddField(
            model_name="pluginmodel",
            name="installed_at",
            field=models.DateTimeField(default=django.utils.timezone.now),
        ),
        migrations.AddField(
            model_name="pluginmodel",
            name="installed_by",
            field=models.CharField(blank=True, max_length=150),
        ),
        migrations.AlterField(
            model_name="pluginmodel",
            name="active",
            field=models.BooleanField(
                default=False,
                help_text="Active plugins add their scripts and styles to the site.",
            ),
        ),
    ]
