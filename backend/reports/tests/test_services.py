from django.contrib.auth import get_user_model

from reports.models import Report
from reports.services import review_reports
from reports.tests.test_models import ReportTestBase

Status = Report.ReviewStatus


class ReviewReportsTests(ReportTestBase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.moderator = get_user_model().objects.create_user(
            email="arif@example.com", full_name="Arif Hossain", password="test-pass-123", is_staff=True
        )

    def setUp(self):
        self.first = self.make_report()
        self.second = self.make_report()
        self.incident.report_count = 2
        self.incident.save()

    def test_accepting_records_who_and_when(self):
        changed = review_reports(Report.objects.all(), Status.ACCEPTED, self.moderator)
        self.assertEqual(changed, 2)
        for report in Report.objects.all():
            self.assertEqual(report.review_status, Status.ACCEPTED)
            self.assertEqual(report.reviewed_by, self.moderator)
            self.assertIsNotNone(report.reviewed_at)

    def test_rejecting_saves_the_note(self):
        review_reports(Report.objects.filter(pk=self.first.pk), Status.REJECTED, self.moderator, "Photo is too dark.")
        self.first.refresh_from_db()
        self.assertEqual(self.first.review_status, Status.REJECTED)
        self.assertEqual(self.first.moderator_note, "Photo is too dark.")

    def test_rejecting_lowers_the_incident_report_count(self):
        review_reports(Report.objects.filter(pk=self.first.pk), Status.REJECTED, self.moderator, "Duplicate.")
        self.incident.refresh_from_db()
        self.assertEqual(self.incident.report_count, 1)

    def test_already_reviewed_reports_are_left_alone(self):
        review_reports(Report.objects.filter(pk=self.first.pk), Status.ACCEPTED, self.moderator)
        changed = review_reports(Report.objects.all(), Status.REJECTED, self.moderator, "Duplicate.")
        self.assertEqual(changed, 1)
        self.first.refresh_from_db()
        self.assertEqual(self.first.review_status, Status.ACCEPTED)

    def test_reports_without_an_incident_can_be_rejected(self):
        loose = self.make_report(incident=None)
        self.assertEqual(review_reports(Report.objects.filter(pk=loose.pk), Status.REJECTED, self.moderator, "Off-topic."), 1)
