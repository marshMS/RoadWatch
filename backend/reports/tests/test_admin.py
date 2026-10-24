from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from reports.models import AIAnalysis, Report
from reports.tests.test_models import ReportTestBase

REPORT_URL = "/admin/reports/report/"
Status = Report.ReviewStatus


class ReportAdminTestBase(ReportTestBase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.citizen.first_name, cls.citizen.last_name = "Sadia", "Islam"
        cls.citizen.save()
        cls.moderator = get_user_model().objects.create_superuser(
            username="nusrat", email="nusrat@example.com", password="test-pass-123"
        )

    def setUp(self):
        self.client.force_login(self.moderator)
        now = timezone.now()
        self.old_pending = self.make_report(created_at=now - timedelta(hours=5))
        self.accepted = self.make_report(
            created_at=now - timedelta(hours=1),
            review_status=Status.ACCEPTED,
            reviewed_by=self.moderator,
            reviewed_at=now,
        )
        self.new_pending = self.make_report(created_at=now - timedelta(minutes=10))

    def changelist(self, query=""):
        response = self.client.get(f"{REPORT_URL}?{query}")
        self.assertEqual(response.status_code, 200)
        return response

    def listed(self, query=""):
        return list(self.changelist(query).context["cl"].result_list)

    def run_action(self, action, *reports, **extra):
        data = {"action": action, "_selected_action": [r.pk for r in reports], **extra}
        return self.client.post(REPORT_URL, data, follow=True)

    def status_of(self, report):
        report.refresh_from_db()
        return report.review_status


class ReportQueueTests(ReportAdminTestBase):

    def test_pending_reports_come_first(self):
        self.assertEqual(self.listed(), [self.new_pending, self.old_pending, self.accepted])

    def test_filter_by_review_status(self):
        self.assertEqual(self.listed("review_status__exact=accepted"), [self.accepted])

    def test_search_by_reporter_name(self):
        self.assertEqual(len(self.listed("q=sadia")), 3)
        self.assertEqual(self.listed("q=rahim"), [])

    def test_list_shows_photo_thumbnail_and_reporter(self):
        response = self.changelist()
        self.assertContains(response, self.old_pending.photo.url)
        self.assertContains(response, "Sadia Islam")

    def test_list_shows_ai_suggestion_with_confidence(self):
        AIAnalysis.objects.create(
            report=self.old_pending,
            status=AIAnalysis.Status.DONE,
            suggested_category=self.pothole,
            confidence=0.82,
        )
        self.assertContains(self.changelist(), "Pothole · 82%")

    def test_report_from_a_deleted_account_still_lists(self):
        self.citizen.delete()
        self.assertContains(self.changelist(), "Deleted account")

    def test_reports_cannot_be_added_by_hand(self):
        self.assertEqual(self.client.get(f"{REPORT_URL}add/").status_code, 403)

    def test_evidence_is_read_only_on_the_change_page(self):
        response = self.client.get(f"{REPORT_URL}{self.old_pending.pk}/change/")
        editable = set(response.context["adminform"].form.fields)
        self.assertEqual(editable, {"category", "incident", "moderator_note"})


class AcceptReportsTests(ReportAdminTestBase):

    def test_accept_marks_reports_reviewed_by_the_moderator(self):
        self.run_action("accept_reports", self.old_pending, self.new_pending)
        for report in (self.old_pending, self.new_pending):
            report.refresh_from_db()
            self.assertEqual(report.review_status, Status.ACCEPTED)
            self.assertEqual(report.reviewed_by, self.moderator)

    def test_accept_reports_how_many_changed(self):
        response = self.run_action("accept_reports", self.old_pending, self.new_pending)
        self.assertContains(response, "2 reports accepted.")

    def test_accept_skips_already_reviewed_reports(self):
        response = self.run_action("accept_reports", self.old_pending, self.accepted)
        self.assertContains(response, "1 report accepted.")


class RejectReportsTests(ReportAdminTestBase):

    def test_first_step_asks_for_a_note_without_changing_anything(self):
        response = self.run_action("reject_reports", self.old_pending)
        self.assertTemplateUsed(response, "admin/reports/report/reject_reports.html")
        self.assertEqual(list(response.context["reports"]), [self.old_pending])
        self.assertEqual(self.status_of(self.old_pending), Status.PENDING)

    def test_confirming_rejects_with_the_note(self):
        response = self.run_action(
            "reject_reports", self.old_pending, confirm="yes", note="The photo is too dark to see the road."
        )
        self.assertContains(response, "1 report rejected.")
        self.old_pending.refresh_from_db()
        self.assertEqual(self.old_pending.review_status, Status.REJECTED)
        self.assertEqual(self.old_pending.moderator_note, "The photo is too dark to see the road.")
        self.assertEqual(self.old_pending.reviewed_by, self.moderator)

    def test_a_note_is_required(self):
        response = self.run_action("reject_reports", self.old_pending, confirm="yes", note="  ")
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(self.status_of(self.old_pending), Status.PENDING)

    def test_rejecting_lowers_the_incident_report_count(self):
        self.incident.report_count = 3
        self.incident.save()
        self.run_action("reject_reports", self.old_pending, confirm="yes", note="Duplicate report.")
        self.incident.refresh_from_db()
        self.assertEqual(self.incident.report_count, 2)

    def test_already_reviewed_reports_are_not_offered(self):
        response = self.run_action("reject_reports", self.old_pending, self.accepted)
        self.assertEqual(list(response.context["reports"]), [self.old_pending])

    def test_nothing_pending_shows_a_warning(self):
        response = self.run_action("reject_reports", self.accepted)
        self.assertContains(response, "No pending reports selected.")
        self.assertEqual(self.status_of(self.accepted), Status.ACCEPTED)
