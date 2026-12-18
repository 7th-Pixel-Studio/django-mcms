# Written for M7b-fix9: the site's own 404 page.

from django.db import migrations, models


class Migration(migrations.Migration):
    """Add ``SiteSettings.not_found_path``."""

    dependencies = [
        ("mcms_sites", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="not_found_path",
            field=models.CharField(
                blank=True,
                default="",
                help_text=(
                    "The page shown when a path has no page (answered with status "
                    "404). It must be published. Empty: MCMS's default 'Page not "
                    "found' page."
                ),
                max_length=255,
                verbose_name="404 page",
            ),
        ),
    ]
