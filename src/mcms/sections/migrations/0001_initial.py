# Written for M12b: shared sections.

import django.core.validators
import django.db.models.deletion
import mcms.core.models.fields
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.CreateModel(
            name='SharedSectionModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('identifier', models.CharField(help_text='How elements name the section, e.g. newsletter-signup. Unique within the site; it cannot be changed later.', max_length=100, validators=[django.core.validators.RegexValidator('^[a-z0-9]+(?:-[a-z0-9]+)*$', 'Use lowercase letters and digits, with dashes between words (newsletter-signup).')])),
                ('name', models.CharField(help_text='Display name.', max_length=255)),
                ('draft_tree', mcms.core.models.fields.OrderedJSONField(help_text='The section\'s tree as the editor last saved it.')),
                ('published_tree', mcms.core.models.fields.OrderedJSONField(blank=True, help_text='The tree pages show; empty until the section is published.', null=True)),
                ('published_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('site', models.ForeignKey(help_text='The site this section belongs to; only its pages can place it.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_shared_sections', to='sites.site')),
            ],
            options={
                'verbose_name': 'Shared section',
                'verbose_name_plural': 'Shared sections',
                'db_table': 'mcms_sections_shared_section',
                'ordering': ('name',),
                'constraints': [models.UniqueConstraint(fields=('site', 'identifier'), name='mcms_sections_unique_identifier_per_site')],
            },
        ),
    ]
