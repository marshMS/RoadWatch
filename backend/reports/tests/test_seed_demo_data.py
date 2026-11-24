import shutil
import tempfile
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core.models import Category, Incident, RepairRecord
from reports.demo_data import CATEGORIES, REPAIRABLE
from reports.models import AIAnalysis, Report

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
        Category.objects.create(slug="contruction_debris", name="Contruction Debris")
        run_seed()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    def test_creates_every_category_and_drops_stale_ones(self):
        slugs = set(Category.objects.values_list("slug", flat=True))
        self.assertEqual(slugs, {slug for slug, _ in CATEGORIES})

    def test_creates_a_realistic_amount_of_data(self):
        self.assertGreaterEqual(Incident.objects.count(), 25)
        self.assertGreater(Report.objects.count(), Incident.objects.count())

    def test_every_status_appears(self):
        statuses = set(Incident.objects.values_list("status", flat=True))
        self.assertEqual(statuses, set(Incident.Status.values))

    def test_report_count_matches_linked_reports(self):
        for incident in Incident.objects.all():
            linked = incident.reports.exclude(review_status=Report.ReviewStatus.REJECTED).count()
            self.assertEqual(incident.report_count, linked, incident)

    def test_seen_times_match_report_times(self):
        for incident in Incident.objects.prefetch_related("reports"):
            times = [report.created_at for report in incident.reports.all()]
            self.assertEqual(incident.first_seen, min(times), incident)
            self.assertEqual(incident.last_seen, max(times), incident)

    def test_status_history_tells_a_consistent_story(self):
        for incident in Incident.objects.prefetch_related("status_history"):
            history = list(incident.status_history.all())
            self.assertEqual(history[0].from_status, "", incident)
            self.assertEqual(history[0].to_status, Incident.Status.UNCONFIRMED, incident)
            self.assertEqual(history[-1].to_status, incident.status, incident)
            for previous, entry in zip(history, history[1:]):
                self.assertEqual(entry.from_status, previous.to_status, incident)

    def test_reviewed_reports_record_who_and_when(self):
        for report in Report.objects.exclude(review_status=Report.ReviewStatus.PENDING):
            self.assertTrue(report.reviewed_by.is_staff, report)
            self.assertGreater(report.reviewed_at, report.created_at, report)

    def test_pending_reports_are_not_reviewed(self):
        pending = Report.objects.filter(review_status=Report.ReviewStatus.PENDING)
        self.assertTrue(pending.exists())
        self.assertFalse(pending.filter(reviewed_by__isnull=False).exists())

    def test_rejected_reports_explain_why(self):
        rejected = Report.objects.filter(review_status=Report.ReviewStatus.REJECTED)
        self.assertTrue(rejected.exists())
        self.assertFalse(rejected.filter(moderator_note="").exists())

    def test_every_report_has_a_photo_and_analysis(self):
        for report in Report.objects.all():
            self.assertTrue(report.photo.storage.exists(report.photo.name), report)
        self.assertEqual(AIAnalysis.objects.count(), Report.objects.count())

    def test_finished_ai_analyses_have_results(self):
        done = AIAnalysis.objects.filter(status=AIAnalysis.Status.DONE)
        self.assertTrue(done.exists())
        self.assertFalse(done.filter(suggested_category__isnull=True).exists())
        self.assertFalse(done.filter(completed_at__isnull=True).exists())

    def test_resolved_repairable_incidents_have_a_finished_repair(self):
        resolved = Incident.objects.filter(status=Incident.Status.RESOLVED, category__slug__in=REPAIRABLE)
        self.assertTrue(resolved.exists())
        for incident in resolved:
            self.assertEqual(incident.repairs.last().stage, RepairRecord.Stage.DONE, incident)

    def test_demo_users_cannot_log_in(self):
        demo_users = get_user_model().objects.exclude(pk=self.real_admin.pk)
        self.assertTrue(demo_users.exists())
        self.assertFalse(any(user.has_usable_password() for user in demo_users))

    def test_running_twice_does_not_duplicate_or_touch_real_users(self):
        counts = (Incident.objects.count(), Report.objects.count(), get_user_model().objects.count())
        run_seed()
        self.assertEqual(
            (Incident.objects.count(), Report.objects.count(), get_user_model().objects.count()), counts
        )
        self.assertTrue(get_user_model().objects.filter(pk=self.real_admin.pk).exists())

    @override_settings(DEBUG=False)
    def test_refuses_without_debug(self):
        with self.assertRaises(CommandError):
            run_seed()
