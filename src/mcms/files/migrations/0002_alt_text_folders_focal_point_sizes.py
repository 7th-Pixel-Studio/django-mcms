# Written for M12a: alt text, folders, focal point and image sizes.

import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_files', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='filemodel',
            name='alt_text',
            field=models.TextField(blank=True, default='', help_text='Describes an image for people who cannot see it. Used where the image is placed without alternative text of its own.'),
        ),
        migrations.AddField(
            model_name='filemodel',
            name='folder',
            field=models.CharField(blank=True, db_index=True, default='', help_text='Folder in the file library, e.g. blog/2026; empty for the top level.', max_length=255),
        ),
        migrations.AddField(
            model_name='filemodel',
            name='focal_x',
            field=models.PositiveSmallIntegerField(default=50, help_text='Focal point, from the left edge (0 to 100 %).', validators=[django.core.validators.MaxValueValidator(100)]),
        ),
        migrations.AddField(
            model_name='filemodel',
            name='focal_y',
            field=models.PositiveSmallIntegerField(default=50, help_text='Focal point, from the top edge (0 to 100 %).', validators=[django.core.validators.MaxValueValidator(100)]),
        ),
        migrations.AddField(
            model_name='filemodel',
            name='width',
            field=models.PositiveIntegerField(blank=True, help_text='Width of an image in pixels (known when Pillow is installed).', null=True),
        ),
        migrations.AddField(
            model_name='filemodel',
            name='height',
            field=models.PositiveIntegerField(blank=True, help_text='Height of an image in pixels (known when Pillow is installed).', null=True),
        ),
    ]
