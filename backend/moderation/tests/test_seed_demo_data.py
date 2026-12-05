import shutil
import tempfile
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from maps.models import Incident
from moderation.demo_data import REPAIRABLE
from moderation.models import AIAnalysis, RepairRecord, Review, Status, StatusHistory

MEDIA_ROOT = tempfile.mkdtemp()


def run_seed():
    call_command("seed_demo_data", stdout=StringIO())


@override_settings(DEBUG=True, MEDIA_ROOT=MEDIA_ROOT)
class SeedDemoDataTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.real_admin = get_user_model().objects.create_superuser(
            email="nawar@example.com", full_name="Nawar", password="test-pass-123"
        )
        run_seed()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def test_every_status_appears(self):
        self.assertEqual(Incident.objects.count(), 40)
        self.assertEqual(set(Review.objects.values_list("status", flat=True)), set(Status.values))

    def test_every_report_is_complete(self):
        for incident in Incident.objects.select_related("user"):
            self.assertTrue(incident.photo and incident.description and incident.title)
            self.assertIsNotNone(incident.user)

    def test_status_history_tells_a_consistent_story(self):
        for review in Review.objects.exclude(status=Status.UNCONFIRMED):
            history = list(StatusHistory.objects.filter(incident=review.pk))
            with self.subTest(incident=review.pk):
                self.assertEqual(history[0].from_status, Status.UNCONFIRMED)
                self.assertEqual(history[-1].to_status, review.status)
                self.assertGreater(history[0].created_at, review.received_at)

    def test_only_confirmed_reports_have_a_severity(self):
        self.assertFalse(Review.objects.filter(status=Status.UNCONFIRMED, severity__isnull=False).exists())
        self.assertFalse(Review.objects.filter(status=Status.CONFIRMED, severity__isnull=True).exists())

    def test_rejections_explain_why(self):
        for entry in StatusHistory.objects.filter(to_status=Status.REJECTED):
            self.assertTrue(entry.note and entry.changed_by)

    def test_every_report_has_an_ai_check(self):
        self.assertEqual(AIAnalysis.objects.count(), 40)
        for analysis in AIAnalysis.objects.filter(status=AIAnalysis.Status.DONE):
            self.assertTrue(analysis.suggested_category and analysis.confidence)

    def test_resolved_repairable_incidents_have_a_finished_repair(self):
        resolved = Incident.objects.filter(review__status=Status.RESOLVED, category__in=REPAIRABLE)
        self.assertTrue(resolved.exists())
        for incident in resolved:
            self.assertTrue(incident.repairs.filter(stage=RepairRecord.Stage.DONE).exists())

    def test_demo_users_log_in_with_the_demo_password(self):
        demo_users = get_user_model().objects.exclude(pk=self.real_admin.pk)
        self.assertEqual(
            sorted(demo_users.values_list("email", flat=True)),
            ["fazly@gmail.com", "rafi@gmail.com", "sadia@gmail.com"],
        )
        self.assertTrue(all(user.check_password("123") for user in demo_users))

    def test_reports_use_the_real_demo_photos(self):
        for incident in Incident.objects.all():
            self.assertTrue(incident.photo.name.startswith("incidents/") and incident.category in incident.photo.name)

    def test_running_twice_does_not_duplicate_or_touch_real_users(self):
        counts = (Incident.objects.count(), get_user_model().objects.count())
        run_seed()
        self.assertEqual((Incident.objects.count(), get_user_model().objects.count()), counts)
        self.assertTrue(get_user_model().objects.filter(pk=self.real_admin.pk).exists())

    @override_settings(DEBUG=False)
    def test_refuses_without_debug(self):
        with self.assertRaises(CommandError):
            run_seed()
