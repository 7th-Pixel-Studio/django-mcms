# Written for M10: who may see a page.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_pages', '0003_search_text_and_form_submissions'),
    ]

    operations = [
        migrations.AddField(
            model_name='pagemodel',
            name='access',
            field=models.JSONField(blank=True, default=dict, help_text='Who may see the page (mcms.core.access.PageAccess); empty for everyone.'),
        ),
    ]
