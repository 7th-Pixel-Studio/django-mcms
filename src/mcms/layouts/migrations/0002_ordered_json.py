# Written for M12a: render trees keep the order of their keys on every database.
# No change to the database tables.

import mcms.core.models.fields
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('mcms_layouts', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='layoutmodel',
            name='render_tree',
            field=mcms.core.models.fields.OrderedJSONField(help_text='Serialized RenderTree representing this layout.'),
        ),
    ]
