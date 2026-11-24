from django.db import migrations, models

CATEGORY_CHOICES = [
    ('pothole', 'Pothole'),
    ('waterlogging', 'Waterlogging'),
    ('road_digging', 'Road digging'),
    ('blocked_road', 'Blocked road'),
    ('broken_drainage', 'Broken drainage'),
    ('construction_debris', 'Construction debris'),
    ('damaged_surface', 'Damaged surface'),
    ('accident_obstruction', 'Accident obstruction'),
]

# The old seed command misspelled this slug
RENAMED = {'contruction_debris': 'construction_debris'}


def copy_category_slugs(apps, schema_editor):
    Incident = apps.get_model('core', 'Incident')
    valid = {value for value, label in CATEGORY_CHOICES}
    for incident in Incident.objects.select_related('category'):
        slug = RENAMED.get(incident.category.slug, incident.category.slug)
        if slug not in valid:
            raise ValueError(f'Incident {incident.pk} has unknown category {slug!r}')
        incident.category_choice = slug
        incident.save(update_fields=['category_choice'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_incident'),
    ]

    operations = [
        # Copy each category's slug to a text field before dropping the table
        migrations.AddField('incident', 'category_choice', models.CharField(max_length=30, default='')),
        migrations.RunPython(copy_category_slugs),
        migrations.RemoveField('incident', 'category'),
        migrations.RenameField('incident', 'category_choice', 'category'),
        migrations.AlterField('incident', 'category', models.CharField(max_length=30, choices=CATEGORY_CHOICES)),
        migrations.DeleteModel('Category'),
        # These fields are no longer on the model
        migrations.AlterModelOptions('incident', {'ordering': ['-id']}),
        migrations.RemoveField('incident', 'severity'),
        migrations.RemoveField('incident', 'status'),
        migrations.RemoveField('incident', 'first_seen'),
        migrations.RemoveField('incident', 'last_seen'),
        migrations.RemoveField('incident', 'report_count'),
        migrations.RemoveField('incident', 'place_name'),
    ]
