from django.db import migrations


def move_content_type(apps, schema_editor):
    # Admin history and permissions point at the "core | incident" content type; move it to maps
    ContentType = apps.get_model("contenttypes", "ContentType")
    if not ContentType.objects.filter(app_label="maps", model="incident").exists():
        ContentType.objects.filter(app_label="core", model="incident").update(app_label="maps")


def move_content_type_back(apps, schema_editor):
    ContentType = apps.get_model("contenttypes", "ContentType")
    ContentType.objects.filter(app_label="maps", model="incident").update(app_label="core")


class Migration(migrations.Migration):
    """Renames the table core_incident -> maps_incident, now that the model lives in maps."""

    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("maps", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelTable(name="incident", table=None),
        migrations.RunPython(move_content_type, move_content_type_back),
    ]
