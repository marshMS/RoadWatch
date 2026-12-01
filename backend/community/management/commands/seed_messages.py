from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from community.models import Message
from users.models import User

# Demo users who send the messages. They can log in with this password.
PASSWORD = "Demo-pass-123"
USERS = [
    ("rahim@example.com", "Rahim"),
    ("sadia@example.com", "Sadia"),
    ("tanvir@example.com", "Tanvir"),
]

# A few messages for each room, oldest first
MESSAGES = {
    Message.Room.DHAKA: [
        "Heavy rain expected this evening, plan your trip early.",
        "Traffic is very slow everywhere today.",
        "Anyone know if the metro is running on time?",
    ],
    Message.Room.MIRPUR: [
        "Water is up to the knees near Section 10.",
        "Road 2 is being dug up, only one lane open.",
        "Water is going down near Section 10 now.",
    ],
    Message.Room.DHANMONDI: [
        "Big pothole on Road 27 near the lake.",
        "Satmasjid Road is jammed, use Road 15 instead.",
    ],
    Message.Room.FARMGATE: [
        "Bricks and sand left on the road near the flyover.",
        "Bus stand area is fully blocked right now.",
    ],
    Message.Room.UTTARA: [
        "Sector 7 road is clear this morning.",
        "Accident near Jasimuddin, two lanes blocked.",
    ],
}


class Command(BaseCommand):
    help = "Fill the community rooms with demo messages."

    def handle(self, *args, **options):
        if not settings.DEBUG:  # for safety, refuse unless DEBUG is True
            raise CommandError("Only allowed when DEBUG is True.")

        users = []
        for email, full_name in USERS:
            user = User.objects.filter(email=email).first()
            if user is None:
                user = User.objects.create_user(email=email, password=PASSWORD, full_name=full_name)
            users.append(user)

        Message.objects.all().delete()  # start clean, so running it again doesn't double the data

        count = 0
        for room, texts in MESSAGES.items():
            for i, text in enumerate(texts):
                Message.objects.create(room=room, user=users[i % len(users)], text=text)
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Created {count} demo messages."))
