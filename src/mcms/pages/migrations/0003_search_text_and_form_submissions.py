# Written for M3c: search text on published versions, and form submissions.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_pages', '0002_seo_fields_and_redirects'),
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.AddField(
            model_name='pageversionmodel',
            name='search_text',
            field=models.TextField(blank=True, default='', editable=False, help_text='Text of the components, stored when published, for site search.'),
        ),
        migrations.CreateModel(
            name='FormSubmissionModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('form', models.CharField(help_text="The form's name (the 'form' field), e.g. contact.", max_length=100)),
                ('page_path', models.CharField(blank=True, default='', help_text='Page the form was on.', max_length=512)),
                ('data', models.JSONField(default=dict, help_text='The submitted fields.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('site', models.ForeignKey(help_text='The site the form was sent from.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_form_submissions', to='sites.site')),
            ],
            options={
                'verbose_name': 'Form submission',
                'verbose_name_plural': 'Form submissions',
                'db_table': 'mcms_pages_form_submission',
                'ordering': ('-created_at',),
            },
        ),
    ]
