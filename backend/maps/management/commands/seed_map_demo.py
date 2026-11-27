import random

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from core.models import Incident

OFFSET = 0.0005  # about 50 m, so pins at the same place don't sit exactly on top of each other

PLACES = [
    ("Bashundhara Residential Area", 23.8189, 90.4368),
    ("Kuril Bishwa Road", 23.8213, 90.4188),
    ("Notun Bazar", 23.7982, 90.4239),
    ("Badda", 23.7842, 90.4305),
    ("North Badda", 23.7854, 90.4279),
]

DESCRIPTIONS = {
    Incident.Category.POTHOLE: "Deep pothole in the middle of the road. Rickshaws have to go around it.",
    Incident.Category.WATERLOGGING: "Knee-deep water after the rain. Small cars cannot pass.",
    Incident.Category.ROAD_DIGGING: "Road dug up for pipe work. Only one lane is open.",
    Incident.Category.BLOCKED_ROAD: "Road is completely blocked. Use another route.",
    Incident.Category.BROKEN_DRAINAGE: "Broken drain cover, dirty water is spilling onto the road.",
    Incident.Category.CONSTRUCTION_DEBRIS: "Bricks and sand left on the roadside are narrowing the road.",
    Incident.Category.DAMAGED_SURFACE: "The road surface is broken and very uneven.",
    Incident.Category.ACCIDENT_OBSTRUCTION: "Damaged vehicles are still on the road after an accident.",
}


class Command(BaseCommand):
    help = "Fill the database with demo incidents."

    def handle(self, *args, **options):
        if not settings.DEBUG:  # for safety, refuse unless DEBUG is True
            raise CommandError("Only allowed when DEBUG is True.")

        Incident.objects.all().delete()  # start clean, so running it again doesn't double the data

        rng = random.Random(42)
        categories = list(Incident.Category)

        for i in range(30):
            category = categories[i % len(categories)]
            place_name, base_lat, base_lng = rng.choice(PLACES)

            Incident.objects.create(
                title=f"{category.label} at {place_name}",
                description=DESCRIPTIONS[category],
                category=category,
                latitude=base_lat + rng.uniform(-OFFSET, OFFSET),
                longitude=base_lng + rng.uniform(-OFFSET, OFFSET),
            )

        self.stdout.write(self.style.SUCCESS("Created 30 demo incidents."))