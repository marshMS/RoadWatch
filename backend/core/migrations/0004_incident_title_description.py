from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_category_choices'),
    ]

    operations = [
        # Incidents that already exist get an empty title and description
        migrations.AddField('incident', 'title', models.CharField(max_length=100, default=''), preserve_default=False),
        migrations.AddField('incident', 'description', models.TextField(default=''), preserve_default=False),
    ]
