import random
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from core.models import Category, Incident

OFFSET = 0.0005  # about 50 m, so pins at the same place don't sit exactly on top of each other

PLACES = [
    ("Bashundhara Residential Area", 23.8189, 90.4368),
    ("Kuril Bishwa Road", 23.8213, 90.4188),
    ("Notun Bazar", 23.7982, 90.4239),
    ("Badda", 23.7842, 90.4305),
    ("North Badda", 23.7854, 90.4279),
]


class Command(BaseCommand):
    help = "Fill the database with demo incidents."

    def handle(self, *args, **options):
        if not settings.DEBUG:  # for safety, refuse unless DEBUG is True
            raise CommandError("Only allowed when DEBUG is True.")

        categories = []  # reference data: create if missing, reuse if present
        for slug, name in [
            ("pothole", "Pothole"),
            ("waterlogging", "Waterlogging"),
            ("road_digging", "Road Digging"),
            ("blocked_road", "Blocked Road"),
            ("broken_drainage", "Broken Drainage"),
            ("construction_debris", "Construction Debris"),
        ]:
            category, created = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            categories.append(category)

        Incident.objects.all().delete()  # start clean, so running it again doesn't double the data

        now = timezone.now()
        rng = random.Random(42)

        statuses = (
            [Incident.Status.UNCONFIRMED] * 9
            + [Incident.Status.CONFIRMED] * 7
            + [Incident.Status.RESOLVED] * 7
            + [Incident.Status.EXPIRED] * 7
        )
        rng.shuffle(statuses)
        severities = (
            [Incident.Severity.HIGH] * 10
            + [Incident.Severity.MEDIUM] * 10
            + [Incident.Severity.LOW] * 10
        )
        rng.shuffle(severities)

        for i in range(30):
            place_name, base_lat, base_lng = rng.choice(PLACES)
            latitude = base_lat + rng.uniform(-OFFSET, OFFSET)
            longitude = base_lng + rng.uniform(-OFFSET, OFFSET)

            first_seen = now - timedelta(days=rng.uniform(0, 14))
            last_seen = first_seen + (now - first_seen) * rng.random()

            if statuses[i] == Incident.Status.UNCONFIRMED:
                report_count = 1
            else:
                report_count = rng.randint(2, 8)

            Incident.objects.create(
                category=categories[i % len(categories)],
                place_name=place_name,
                severity=severities[i],
                status=statuses[i],
                latitude=latitude,
                longitude=longitude,
                first_seen=first_seen,
                last_seen=last_seen,
                report_count=report_count,
            )

        self.stdout.write(self.style.SUCCESS("Created 30 demo incidents."))