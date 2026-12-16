# Written for M3b: search-engine fields on pages, and redirects.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_pages', '0001_initial'),
        ('sites', '0002_alter_domain_unique'),
    ]

    operations = [
        migrations.AddField(
            model_name='pagemodel',
            name='description',
            field=models.TextField(blank=True, default='', help_text='Meta description: a sentence or two shown by search engines.', max_length=300),
        ),
        migrations.AddField(
            model_name='pagemodel',
            name='language',
            field=models.CharField(blank=True, default='', help_text="Language of the page as a BCP 47 tag, e.g. 'en' or 'fr-CA'. Empty means the site's LANGUAGE_CODE.", max_length=35),
        ),
        migrations.AddField(
            model_name='pagemodel',
            name='noindex',
            field=models.BooleanField(default=False, help_text='Ask search engines not to index this page, and leave it out of the sitemap.'),
        ),
        migrations.AlterField(
            model_name='pagemodel',
            name='path',
            field=models.CharField(help_text="Absolute URL path of the page, unique within its site. Parts in angle brackets are parameters: /blog/<slug>/ serves /blog/hello/ with --url.slug-- = 'hello'. Use <int:id> for numbers only.", max_length=512),
        ),
        migrations.CreateModel(
            name='RedirectModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('old_path', models.CharField(help_text='Path that is redirected, e.g. /old-about/.', max_length=512)),
                ('new_path', models.CharField(help_text='Where visitors are sent: a path on this site, or a full URL.', max_length=512)),
                ('permanent', models.BooleanField(default=True, help_text='Permanent (301) tells search engines the page moved for good.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('site', models.ForeignKey(help_text='The site this redirect belongs to.', on_delete=django.db.models.deletion.CASCADE, related_name='mcms_redirects', to='sites.site')),
            ],
            options={
                'verbose_name': 'Redirect',
                'verbose_name_plural': 'Redirects',
                'db_table': 'mcms_pages_redirect',
                'ordering': ('site', 'old_path'),
                'constraints': [models.UniqueConstraint(fields=('site', 'old_path'), name='mcms_pages_unique_redirect_per_site')],
            },
        ),
    ]
