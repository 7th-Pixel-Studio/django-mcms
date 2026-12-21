# Written for M12a: theme JSON keeps its order on every database (O7).
# No change to the database tables: the field type is the same; only how the
# value is written changes. Values stored before are read as they are.

import mcms.core.models.fields
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_design', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='thememodel',
            name='breakpoints',
            field=mcms.core.models.fields.OrderedJSONField(),
        ),
        migrations.AlterField(
            model_name='thememodel',
            name='tokens',
            field=mcms.core.models.fields.OrderedJSONField(),
        ),
        migrations.AlterField(
            model_name='thememodel',
            name='styles',
            field=mcms.core.models.fields.OrderedJSONField(),
        ),
        migrations.AlterField(
            model_name='thememodel',
            name='metadata',
            field=mcms.core.models.fields.OrderedJSONField(),
        ),
        migrations.AlterField(
            model_name='thememodel',
            name='effects',
            field=mcms.core.models.fields.OrderedJSONField(null=True),
        ),
        migrations.AlterField(
            model_name='thememodel',
            name='animations',
            field=mcms.core.models.fields.OrderedJSONField(null=True),
        ),
    ]
