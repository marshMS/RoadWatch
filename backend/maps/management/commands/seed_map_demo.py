import random 
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from core.models import Category, Incident

class Command(BaseCommand):
    help = "Fill the database with demo incidents."

    def handle(self, *args, **options):
        if not settings.DEBUG:          # for safety, refuse unless debug is true
            raise CommandError("Only allowed when DEBUG is True.")

        categories = []         # reference data: create if missing, reuse if present
        for slug, name in [("pothole" , "Pothole"), ("waterlogging", "Waterlogging"), ("road_digging","Road Digging"), ("blocked_road", "Blocked Road"), ("broken_drainage", "Broken Drainage"), ("contruction_debris", "Contruction Debris")]:
            category, created = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            categories.append(category)

        Incident.objects.all().delete()         # start clean, running multiple time doesn't double data

        now = timezone.now()
        rng = random.Random(42)

        statuses = [Incident.Status.UNCONFIRMED] * 9 + [Incident.Status.CONFIRMED] * 7 + [Incident.Status.RESOLVED] * 7 + [Incident.Status.EXPIRED] * 7
        rng.shuffle(statuses)
        severities = [Incident.Severity.HIGH] * 10 + [Incident.Severity.MEDIUM] * 10 + [Incident.Severity.LOW] * 10
        rng.shuffle(severities)
        places = ["Bashundhara Gate 2", "Kuril Flyover", "Notun Bazar", "Shantibagh", "Middle Badda", "Badda"]
        report_count = 0

        for i in range(30):
            first_seen = now -timedelta(days=rng.uniform(0, 14))
            if(statuses[i] == "unconfirmed"):
                report_count = 1
            else:
                report_count = rng.randint(2, 8)
            inc = Incident.objects.create(
                    category=categories[i % len(categories)],
                    place_name=rng.choices(places),
                    severity=severities[i],
                    status=statuses[i],
                    latitude=23.815 + rng.uniform(-0.02, 0.02),
                    longitude=90.426 + rng.uniform(-0.02, 0.02),
                    first_seen=first_seen,
                    last_seen=first_seen + (now - first_seen) * rng.random()
            )
            if(inc.status == "unconfirmed"): 
                report_count +=1

        self.stdout.write(self.style.SUCCESS("Created 30 demo incidents."))     # console output, meaning successful execution