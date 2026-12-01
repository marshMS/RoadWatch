from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError

from core.models import Incident
from users.models import User

# One real photo per category, e.g. maps/demo_photos/pothole.jpg
PHOTOS_FOLDER = Path(__file__).resolve().parents[2] / "demo_photos"

# Every demo user logs in with this password. Only for testing on your own PC.
PASSWORD = "123"

# (email, full name, phone). Fazly gets the most reports, to test My Reports in the app.
USERS = [
    ("fazly@gmail.com", "Fazly Fardin", "01711000001"),
    ("sadia@gmail.com", "Sadia Islam", "01811000002"),
    ("rafi@gmail.com", "Rafi Ahmed", "01911000003"),
    ("nusrat@gmail.com", "Nusrat Jahan", "01611000004"),
]

C = Incident.Category

# What people would really send: (who, category, latitude, longitude, title, description)
REPORTS = [
    ("fazly@gmail.com", C.WATERLOGGING, 23.8069, 90.3687,
     "Knee-deep water at Mirpur 10 roundabout",
     "After last night's rain the whole roundabout is under water. Rickshaws are getting stuck and buses are going very slowly."),
    ("fazly@gmail.com", C.POTHOLE, 23.7536, 90.3740,
     "Big pothole on Dhanmondi Road 27",
     "Deep pothole in the left lane near the Road 27 signal. A motorbike almost fell in it this morning."),
    ("fazly@gmail.com", C.ROAD_DIGGING, 23.7577, 90.3897,
     "Road dug up beside Farmgate footbridge",
     "WASA pipe work has dug up half the road. Only one lane is open and there is a long jam towards Karwan Bazar."),
    ("fazly@gmail.com", C.CONSTRUCTION_DEBRIS, 23.8697, 90.3933,
     "Bricks and sand on the road at Uttara Sector 7",
     "A building site has left bricks and sand on the road for three days. Cars have to go around it into the next lane."),
    ("fazly@gmail.com", C.BROKEN_DRAINAGE, 23.7937, 90.4066,
     "Open drain on Banani Road 11",
     "The drain cover is broken and the drain is open. Dirty water spills onto the road and it is dangerous at night."),
    ("fazly@gmail.com", C.DAMAGED_SURFACE, 23.7802, 90.4264,
     "Broken road surface on Badda Link Road",
     "The whole stretch is broken and bumpy. Water stays in the cracks after rain."),
    ("sadia@gmail.com", C.WATERLOGGING, 23.7337, 90.3847,
     "New Market area flooded",
     "Water is above the ankles in front of New Market gate 2. Shops have put sandbags at their doors."),
    ("sadia@gmail.com", C.ACCIDENT_OBSTRUCTION, 23.7781, 90.4006,
     "Bus and truck collision near Mohakhali",
     "A bus hit a truck near the bus terminal. Both are still on the road and two lanes are blocked."),
    ("sadia@gmail.com", C.POTHOLE, 23.7490, 90.4060,
     "Potholes at Moghbazar crossing",
     "Several potholes right under the flyover. Cars brake suddenly to avoid them."),
    ("sadia@gmail.com", C.BLOCKED_ROAD, 23.7330, 90.4172,
     "Road closed at Shapla Chattar",
     "Police have closed the road for a rally. Traffic is sent back towards Dainik Bangla."),
    ("sadia@gmail.com", C.ROAD_DIGGING, 23.7614, 90.4205,
     "Gas line work at Rampura Bridge",
     "Titas is digging along the bridge approach. The road is narrow and very slow in the evening."),
    ("rafi@gmail.com", C.BROKEN_DRAINAGE, 23.7746, 90.3654,
     "Overflowing drain at Shyamoli Square",
     "The drain is blocked and overflowing near the bus stop. The road smells bad and water is spreading."),
    ("rafi@gmail.com", C.DAMAGED_SURFACE, 23.7104, 90.4347,
     "Cracked road at Jatrabari crossing",
     "Heavy trucks have broken the road surface. There are deep cracks across both lanes."),
    ("rafi@gmail.com", C.CONSTRUCTION_DEBRIS, 23.7639, 90.3925,
     "Rods and debris in Tejgaon",
     "Steel rods and broken concrete are lying on the road beside a factory. Very risky for bikes."),
    ("rafi@gmail.com", C.WATERLOGGING, 23.7509, 90.4143,
     "Water at Malibagh rail gate",
     "Rain water has collected at the rail crossing. Cars are stopping before the gate and causing a jam."),
    ("rafi@gmail.com", C.BLOCKED_ROAD, 23.8184, 90.4202,
     "Broken-down truck on Kuril flyover",
     "A loaded truck broke down on the flyover ramp. Only one lane is moving."),
    ("nusrat@gmail.com", C.POTHOLE, 23.7397, 90.4142,
     "Pothole in front of Shantinagar market",
     "A wide pothole has opened in front of the market. Rickshaws tip when they go through it."),
    ("nusrat@gmail.com", C.ACCIDENT_OBSTRUCTION, 23.7806, 90.4167,
     "Car crash at Gulshan 1 circle",
     "Two cars collided at the circle. They have not been moved yet and traffic is going around them."),
    ("nusrat@gmail.com", C.ROAD_DIGGING, 23.7974, 90.4235,
     "Metro work narrows the road at Notun Bazar",
     "The road is dug up for metro rail work. Only a small part of the road is open for cars."),
    ("nusrat@gmail.com", C.DAMAGED_SURFACE, 23.7598, 90.3626,
     "Uneven road near Mohammadpur Town Hall",
     "The road was repaired badly and is now uneven. Cars scrape the bottom at the bump."),
    ("nusrat@gmail.com", C.BROKEN_DRAINAGE, 23.7389, 90.3836,
     "Missing drain cover at Science Lab",
     "A drain cover is missing near the crossing. Someone put a stick in it as a warning."),
    ("nusrat@gmail.com", C.CONSTRUCTION_DEBRIS, 23.8136, 90.4246,
     "Sand pile at Bashundhara gate",
     "A big pile of sand is on the road beside the gate. It spreads onto the road when it rains."),
    ("sadia@gmail.com", C.BLOCKED_ROAD, 23.7511, 90.3934,
     "Karwan Bazar road blocked by trucks",
     "Trucks unloading at the kitchen market are blocking the main road in the morning."),
    ("rafi@gmail.com", C.ACCIDENT_OBSTRUCTION, 23.7781, 90.3800,
     "Motorbike accident at Agargaon",
     "A motorbike and a CNG collided near Taltola. The CNG is still lying on the road."),
]


class Command(BaseCommand):
    help = "Fill the database with demo users and real-looking incidents, each with a photo."

    def handle(self, *args, **options):
        if not settings.DEBUG:  # for safety, refuse unless DEBUG is True
            raise CommandError("Only allowed when DEBUG is True.")

        # Start clean, so running it again doesn't double the data. Delete the old photo files too.
        for incident in Incident.objects.all():
            incident.photo.delete(save=False)
        Incident.objects.all().delete()

        users = self.create_users()

        for email, category, latitude, longitude, title, description in REPORTS:
            Incident.objects.create(
                user=users[email],
                title=title,
                description=description,
                category=category,
                photo=self.photo_for(category),
                latitude=latitude,
                longitude=longitude,
            )

        self.stdout.write(self.style.SUCCESS(f"Created {len(REPORTS)} demo incidents."))
        self.stdout.write(f"Log in as any demo user with the password {PASSWORD}, e.g. fazly@gmail.com")

    def photo_for(self, category):
        """A copy of the category's photo from the demo_photos folder, ready to save on an incident"""
        photo = PHOTOS_FOLDER / f"{category}.jpg"
        # A new file name every run, e.g. pothole_3f9a1c.jpg. If the name were reused,
        # the phone would show the old picture it cached for that address.
        return ContentFile(photo.read_bytes(), name=f"{category}_{uuid4().hex[:6]}.jpg")

    def create_users(self):
        """Creates the demo users if they don't exist, and sets their password. Returns them by email."""
        users = {}
        for email, full_name, phone in USERS:
            user = User.objects.filter(email=email).first()
            if user is None:
                user = User.objects.create_user(email=email, password=PASSWORD, full_name=full_name, phone=phone)
            else:
                # The password may have been changed while testing, so set it again
                user.set_password(PASSWORD)
                user.save()
            users[email] = user
        return users
