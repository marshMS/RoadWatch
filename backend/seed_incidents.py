
from maps.models import Incident

# Each location has a central coordinate.
# Coordinates are approximate and intended for testing.
locations = [
    ("Mirpur 10", 23.8067, 90.3686),
    ("Mirpur 1", 23.7956, 90.3537),
    ("Mirpur 2", 23.8030, 90.3610),
    ("Dhanmondi 27", 23.7465, 90.3742),
    ("Dhanmondi 15", 23.7415, 90.3760),
    ("Farmgate", 23.7578, 90.3890),
    ("Karwan Bazar", 23.7508, 90.3910),
    ("Gulshan 2", 23.7937, 90.4140),
    ("Banani", 23.7937, 90.4066),
    ("Uttara Sector 7", 23.8738, 90.4000),
]

incidents = [
    ("pothole", "Large pothole on the road",
     "A large pothole is creating difficulties for passing vehicles."),
    ("waterlogging", "Waterlogging on the street",
     "Rainwater has accumulated on the road, making transportation difficult."),
    ("road_digging", "Ongoing road excavation",
     "Road excavation work is causing traffic disruption."),
    ("blocked_road", "Road partially blocked",
     "Construction materials are blocking part of the road."),
    ("broken_drainage", "Damaged roadside drainage",
     "The roadside drainage system appears damaged."),
    ("construction_debris", "Construction debris on road",
     "Broken bricks and construction materials are scattered across the road."),
    ("damaged_surface", "Damaged road surface",
     "The road surface is uneven and needs maintenance."),
    ("accident_obstruction", "Accident causing obstruction",
     "An accident has left debris obstructing part of the road."),
]

# Four incidents per area = 40 incidents.
# Locations are slightly offset so incidents are not all at one coordinate.
offsets = [
    (0.0000, 0.0000),
    (0.0015, 0.0010),
    (-0.0012, 0.0018),
    (0.0010, -0.0015),
]

created = 0
existing = 0

for area_index, (area, base_lat, base_lon) in enumerate(locations):
    for offset_index, (lat_offset, lon_offset) in enumerate(offsets):

        category, title, description = incidents[
            (area_index + offset_index) % len(incidents)
        ]

        latitude = base_lat + lat_offset
        longitude = base_lon + lon_offset

        incident, was_created = Incident.objects.get_or_create(
            title=f"{title} - {area} {offset_index + 1}",
            latitude=latitude,
            longitude=longitude,
            defaults={
                "description": f"{description} Reported near {area}.",
                "category": category,
                "resolved": (offset_index == 3),
                "user": None,
            },
        )

        if was_created:
            created += 1
            print(f"CREATED: {incident.title}")
        else:
            existing += 1
            print(f"EXISTS: {incident.title}")

print("\n========== SEED SUMMARY ==========")
print(f"New incidents: {created}")
print(f"Already existed: {existing}")
print(f"Total generated: {created + existing}")
print("==================================")
