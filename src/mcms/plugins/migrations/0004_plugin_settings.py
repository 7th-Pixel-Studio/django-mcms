# Written for M13a: the settings a site gives a plugin.

import django.db.models.deletion
import mcms.core.models.fields
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_plugins', '0003_plugin_versions'),
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.CreateModel(
            name='PluginSettingsModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('plugin', models.CharField(help_text="The plugin's identifier, e.g. cookie_consent.", max_length=100)),
                ('values', mcms.core.models.fields.OrderedJSONField(blank=True, default=dict, help_text='The values, by setting name.')),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('updated_by', models.CharField(blank=True, max_length=150)),
                ('site', models.ForeignKey(help_text='The site these values are for.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_plugin_settings', to='sites.site')),
            ],
            options={
                'verbose_name': 'Plugin settings',
                'verbose_name_plural': 'Plugin settings',
                'db_table': 'mcms_plugins_settings',
                'ordering': ('plugin', 'site__domain'),
                'constraints': [models.UniqueConstraint(fields=('site', 'plugin'), name='mcms_plugins_settings_unique_site_plugin')],
            },
        ),
    ]
