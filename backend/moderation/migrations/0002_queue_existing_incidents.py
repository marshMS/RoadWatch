from django.db import migrations


def queue_existing_incidents(apps, schema_editor):
    # New incidents get a review from a signal; ones made before this app need theirs here
    Incident = apps.get_model("core", "Incident")
    Review = apps.get_model("moderation", "Review")
    Review.objects.bulk_create(
        Review(incident_id=pk) for pk in Incident.objects.filter(review=None).values_list("pk", flat=True)
    )


class Migration(migrations.Migration):

    dependencies = [
        ("moderation", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(queue_existing_incidents, migrations.RunPython.noop),
    ]
