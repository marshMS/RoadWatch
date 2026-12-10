from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    """The Incident model, moved here from the old "core" app.

    On a database that already ran core's migrations, Django sees that every migration
    listed in `replaces` is applied and treats this one as applied too, so the existing
    core_incident table and its rows are kept. On a new database this creates the table.
    """

    initial = True

    replaces = [
        ("core", "0001_initial"),
        ("core", "0002_incident"),
        ("core", "0003_category_choices"),
        ("core", "0004_incident_title_description"),
        ("core", "0005_incident_user"),
        ("core", "0006_incident_photo"),
    ]

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Incident',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('latitude', models.FloatField()),
                ('longitude', models.FloatField()),
                ('category', models.CharField(choices=[('pothole', 'Pothole'), ('waterlogging', 'Waterlogging'), ('road_digging', 'Road digging'), ('blocked_road', 'Blocked road'), ('broken_drainage', 'Broken drainage'), ('construction_debris', 'Construction debris'), ('damaged_surface', 'Damaged surface'), ('accident_obstruction', 'Accident obstruction')], max_length=30)),
                ('title', models.CharField(max_length=100)),
                ('description', models.TextField()),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='incidents', to=settings.AUTH_USER_MODEL)),
                ('photo', models.ImageField(blank=True, upload_to='incidents/%Y/%m/')),
            ],
            options={
                'ordering': ['-id'],
                # the old table name; the next migration renames it to maps_incident
                'db_table': 'core_incident',
            },
        ),
    ]
