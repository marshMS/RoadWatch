import shutil
import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.utils import timezone

from core.models import Category, Incident
from reports.models import AIAnalysis, Report

MEDIA_ROOT = tempfile.mkdtemp()

# Smallest valid GIF, enough for an ImageField
PIXEL = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01"
    b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)


@override_settings(MEDIA_ROOT=MEDIA_ROOT)
class ReportTestBase(TestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_ROOT, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cls.citizen = get_user_model().objects.create_user(
            email="sadia@example.com", full_name="Sadia Islam", password="test-pass-123"
        )
        cls.pothole = Category.objects.create(slug="pothole", name="Pothole")
        now = timezone.now()
        cls.incident = Incident.objects.create(
            category=cls.pothole,
            severity=Incident.Severity.MEDIUM,
            place_name="Farmgate",
            latitude=23.7577,
            longitude=90.3897,
            first_seen=now,
            last_seen=now,
        )

    def make_report(self, **fields):
        defaults = {
            "user": self.citizen,
            "category": self.pothole,
            "incident": self.incident,
            "photo": SimpleUploadedFile("pothole.gif", PIXEL, content_type="image/gif"),
            "latitude": 23.7577,
            "longitude": 90.3897,
        }
        return Report.objects.create(**{**defaults, **fields})


class ReportModelTests(ReportTestBase):

    def test_new_report_is_pending_review(self):
        report = self.make_report()
        self.assertEqual(report.review_status, Report.ReviewStatus.PENDING)
        self.assertIsNone(report.reviewed_by)
        self.assertIsNone(report.reviewed_at)

    def test_photo_is_stored_under_reports(self):
        report = self.make_report()
        self.assertTrue(report.photo.name.startswith("reports/"))

    def test_str_shows_reference_and_category(self):
        report = self.make_report()
        self.assertEqual(str(report), f"R-{report.pk} · Pothole")

    def test_newest_reports_come_first(self):
        older = self.make_report(created_at=timezone.now() - timedelta(hours=3))
        newer = self.make_report()
        self.assertEqual(list(Report.objects.all()), [newer, older])

    def test_report_survives_account_deletion(self):
        report = self.make_report()
        self.citizen.delete()
        report.refresh_from_db()
        self.assertIsNone(report.user)

    def test_report_survives_incident_deletion(self):
        report = self.make_report()
        self.incident.delete()
        report.refresh_from_db()
        self.assertIsNone(report.incident)

    def test_incident_lists_its_reports(self):
        report = self.make_report()
        self.assertEqual(list(self.incident.reports.all()), [report])


class AIAnalysisModelTests(ReportTestBase):

    def test_new_analysis_is_pending(self):
        analysis = AIAnalysis.objects.create(report=self.make_report())
        self.assertEqual(analysis.status, AIAnalysis.Status.PENDING)
        self.assertEqual(analysis.raw_response, {})

    def test_report_has_at_most_one_analysis(self):
        report = self.make_report()
        AIAnalysis.objects.create(report=report)
        with self.assertRaises(IntegrityError):
            AIAnalysis.objects.create(report=report)

    def test_analysis_is_reachable_from_report(self):
        report = self.make_report()
        analysis = AIAnalysis.objects.create(report=report, suggested_category=self.pothole)
        self.assertEqual(report.ai_analysis, analysis)

    def test_analysis_is_deleted_with_its_report(self):
        report = self.make_report()
        AIAnalysis.objects.create(report=report)
        report.delete()
        self.assertFalse(AIAnalysis.objects.exists())
