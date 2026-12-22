# Written for M14a: the theme store.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('mcms_design', '0002_ordered_json'),
    ]

    operations = [
        migrations.CreateModel(
            name='StoreThemeModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('store_identifier', models.CharField(help_text="The theme's identifier in the store (business).", max_length=50)),
                ('version', models.CharField(help_text='The installed version.', max_length=50)),
                ('repository', models.CharField(blank=True, default='', help_text='owner/name on GitHub; empty for a package installed from a file.', max_length=150)),
                ('commit', models.CharField(blank=True, default='', max_length=40)),
                ('sha256', models.CharField(help_text="Digest of the package's files.", max_length=64)),
                ('package', models.JSONField(help_text="The package's starter and credits (mcms.themestore.package).")),
                ('installed_at', models.DateTimeField(auto_now_add=True)),
                ('installed_by', models.CharField(blank=True, default='', max_length=150)),
                ('theme', models.OneToOneField(help_text='The theme this version was installed as.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_store_install', to='mcms_design.thememodel')),
            ],
            options={
                'verbose_name': 'Store theme',
                'verbose_name_plural': 'Store themes',
                'db_table': 'mcms_themestore_install',
                'ordering': ('store_identifier', '-installed_at'),
                'constraints': [models.UniqueConstraint(fields=('store_identifier', 'version'), name='mcms_themestore_unique_version')],
            },
        ),
    ]
