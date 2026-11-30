from django.core.management.base import BaseCommand
from places.models import Area

AREAS = [
    ("Bashundhara R/A", ["Bashundhara", "Bashundhara Residential Area", "বসুন্ধরা"], (23.808, 23.835, 90.420, 90.455)),
    ("Badda", ["Middle Badda", "North Badda", "Uttar Badda", "বাড্ডা"], (23.770, 23.795, 90.415, 90.440)),
    ("Gulshan", ["Gulshan 1", "Gulshan 2", "গুলশান"], (23.775, 23.805, 90.405, 90.425)),
    ("Banani", ["বনানী"], (23.785, 23.800, 90.395, 90.410)),
    ("Baridhara", ["Baridhara DOHS", "বারিধারা"], (23.795, 23.808, 90.414, 90.428)),
    ("Khilkhet", ["খিলক্ষেত"], (23.823, 23.840, 90.412, 90.428)),
    ("Nikunja", ["Nikunja 1", "Nikunja 2", "নিকুঞ্জ"], (23.826, 23.840, 90.410, 90.424)),
    ("Uttara", ["উত্তরা"], (23.855, 23.895, 90.370, 90.410)),
    ("Mohakhali", ["মহাখালী"], (23.772, 23.785, 90.390, 90.405)),
    ("Tejgaon", ["Tejgaon I/A", "তেজগাঁও"], (23.752, 23.775, 90.383, 90.405)),
    ("Farmgate", ["ফার্মগেট"], (23.752, 23.762, 90.384, 90.394)),
    ("Dhanmondi", ["Dhanmondi R/A", "ধানমন্ডি"], (23.735, 23.760, 90.365, 90.385)),
    ("Mirpur", ["Mirpur 10", "মিরপুর"], (23.790, 23.830, 90.345, 90.385)),
    ("Mohammadpur", ["মোহাম্মদপুর"], (23.750, 23.775, 90.345, 90.370)),
    ("Motijheel", ["মতিঝিল"], (23.726, 23.740, 90.410, 90.426)),
    ("Rampura", ["রামপুরা"], (23.753, 23.770, 90.413, 90.430)),
    ("Aftabnagar", ["আফতাবনগর"], (23.760, 23.775, 90.435, 90.452)),
    ("Shahbag", ["শাহবাগ"], (23.733, 23.744, 90.390, 90.400)),
]


class Command(BaseCommand):
    help = "Create or update the known Dhaka areas used by place search."

    def handle(self, *args, **options):
        created_count = 0

        for name, aliases, (min_lat, max_lat, min_lng, max_lng) in AREAS:
            _, created = Area.objects.update_or_create(
                name=name,
                defaults={
                    "aliases": "\n".join(aliases),
                    "kind": Area.Kind.AREA,
                    "min_lat": min_lat,
                    "max_lat": max_lat,
                    "min_lng": min_lng,
                    "max_lng": max_lng,
                },
            )
            if created:
                created_count += 1

        updated_count = len(AREAS) - created_count
        self.stdout.write(
            self.style.SUCCESS(f"Areas: {created_count} created, {updated_count} updated.")
        )