# Written for M12c: menus.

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
            name='MenuModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('identifier', models.CharField(help_text='How menu elements name the menu, e.g. main. Unique within the site; it cannot be changed later.', max_length=100, validators=[django.core.validators.RegexValidator('^[a-z0-9]+(?:-[a-z0-9]+)*$', 'Use lowercase letters and digits, with dashes between words (main, footer-links).')])),
                ('name', models.CharField(help_text='Display name.', max_length=255)),
                ('items', mcms.core.models.fields.OrderedJSONField(blank=True, default=list, help_text='The links, in order, each with its links inside (mcms.menus.items).')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('site', models.ForeignKey(help_text='The site this menu belongs to; its links may lead to its pages.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_menus', to='sites.site')),
            ],
            options={
                'verbose_name': 'Menu',
                'verbose_name_plural': 'Menus',
                'db_table': 'mcms_menus_menu',
                'ordering': ('name',),
                'constraints': [models.UniqueConstraint(fields=('site', 'identifier'), name='mcms_menus_unique_identifier_per_site')],
            },
        ),
    ]
