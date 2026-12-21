# Written for M12a: render trees and form submissions keep the order of their
# keys on every database. No change to the database tables.

import mcms.core.models.fields
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_pages', '0004_pagemodel_access'),
    ]

    operations = [
        migrations.AlterField(
            model_name='pageversionmodel',
            name='render_tree',
            field=mcms.core.models.fields.OrderedJSONField(help_text='Serialized RenderTree representing this version.'),
        ),
        migrations.AlterField(
            model_name='formsubmissionmodel',
            name='data',
            field=mcms.core.models.fields.OrderedJSONField(default=dict, help_text='The submitted fields.'),
        ),
    ]
