import shutil
import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from maps.models import Incident
from moderation.models import Review, Status

MEDIA_ROOT = tempfile.mkdtemp()
PASSWORD = "test-pass-123"

# Smallest valid GIF, enough for an ImageField
PIXEL = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01"
    b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)

FARMGATE = (23.7577, 90.3897)
KARWAN_BAZAR = (23.7511, 90.3934)


def make_user(email, name, **fields):
    return get_user_model().objects.create_user(email=email, full_name=name, password=PASSWORD, **fields)


def make_incident(title="Pothole at Farmgate", *, status=Status.UNCONFIRMED, severity=None, received_at=None,
                  place=FARMGATE, **fields):
    """An incident as the app sends it, then moved to where a moderator left it."""
    defaults = {
        "description": "Deep pothole at the turn.",
        "category": Incident.Category.POTHOLE,
        "photo": SimpleUploadedFile("pothole.gif", PIXEL, content_type="image/gif"),
        "latitude": place[0],
        "longitude": place[1],
    }
    incident = Incident.objects.create(title=title, **{**defaults, **fields})
    Review.objects.filter(incident=incident).update(
        status=status, severity=severity, received_at=received_at or timezone.now()
    )
    return Incident.objects.select_related("review").get(pk=incident.pk)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ModerationTestCase(TestCase):
    """
    An administrator, a citizen and three of the citizen's reports:

        old      pothole       unconfirmed  5 hours ago     Farmgate
        checked  pothole       confirmed    1 hour ago      Karwan Bazar, high severity
        new      waterlogging  unconfirmed  10 minutes ago  Farmgate
    """

    @classmethod
    def setUpTestData(cls):
        cls.moderator = get_user_model().objects.create_superuser(
            email="nusrat@example.com", full_name="Nusrat Jahan", password=PASSWORD
        )
        cls.citizen = make_user("sadia@example.com", "Sadia Islam")
        now = timezone.now()
        cls.old = make_incident(user=cls.citizen, received_at=now - timedelta(hours=5))
        cls.checked = make_incident(
            "Pothole at Karwan Bazar", user=cls.citizen, status=Status.CONFIRMED, severity=3,
            received_at=now - timedelta(hours=1), place=KARWAN_BAZAR,
        )
        cls.new = make_incident(
            "Water at Farmgate", user=cls.citizen, category=Incident.Category.WATERLOGGING,
            received_at=now - timedelta(minutes=10),
        )

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.client.force_login(self.moderator)

    def status_of(self, incident):
        return Review.objects.get(pk=incident.pk).status
