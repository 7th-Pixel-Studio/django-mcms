# Written for M7b-fix16: e-mail addresses notified of form submissions.

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("mcms_sites", "0002_sitesettings_not_found_path"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="form_notify_emails",
            field=models.TextField(
                blank=True,
                default="",
                help_text=(
                    "Addresses to e-mail each form submission to, one per line "
                    "(or separated by commas). Empty: MCMS_FORMS_NOTIFY_EMAILS, "
                    "if set."
                ),
                verbose_name="form notification e-mails",
            ),
        ),
    ]
