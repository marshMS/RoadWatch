from datetime import timedelta

from django.utils import timezone

from core.models import Incident, StatusHistory
from reports.models import AIAnalysis, Report
from reports.templatetags.moderation import moderation_summary
from reports.tests.test_admin import ReportAdminTestBase

DASHBOARD_URL = "/admin/"


class ModerationSummaryTests(ReportAdminTestBase):

    def test_counts_what_needs_attention(self):
        AIAnalysis.objects.create(report=self.accepted, status=AIAnalysis.Status.FAILED)
        summary = moderation_summary()
        self.assertEqual(summary["pending_reports"], 2)
        self.assertEqual(summary["unconfirmed_incidents"], 1)
        self.assertEqual(summary["active_incidents"], 0)
        self.assertEqual(summary["failed_ai_checks"], 1)

    def test_oldest_pending_reports_come_first(self):
        self.assertEqual(list(moderation_summary()["oldest_pending"]), [self.old_pending, self.new_pending])

    def test_oldest_pending_is_capped_at_five(self):
        for hours in range(6):
            self.make_report(created_at=timezone.now() - timedelta(days=1, hours=hours))
        self.assertEqual(len(moderation_summary()["oldest_pending"]), 5)

    def test_recent_changes_are_newest_first(self):
        now = timezone.now()
        older = StatusHistory.objects.create(
            incident=self.incident, to_status=Incident.Status.UNCONFIRMED, created_at=now - timedelta(hours=2)
        )
        newer = StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.moderator,
            created_at=now,
        )
        self.assertEqual(list(moderation_summary()["recent_changes"]), [newer, older])


class DashboardPageTests(ReportAdminTestBase):

    def test_stats_link_to_the_filtered_lists(self):
        response = self.client.get(DASHBOARD_URL)
        for url in (
            "/admin/reports/report/?review_status__exact=pending",
            "/admin/core/incident/?status__exact=unconfirmed",
            "/admin/core/incident/?status__exact=confirmed",
            "/admin/reports/aianalysis/?status__exact=failed",
        ):
            self.assertContains(response, url)

    def test_lists_pending_reports_with_their_place(self):
        response = self.client.get(DASHBOARD_URL)
        self.assertContains(response, f"/admin/reports/report/{self.old_pending.pk}/change/")
        self.assertContains(response, "Farmgate")

    def test_empty_queue_says_so(self):
        Report.objects.filter(review_status=Report.ReviewStatus.PENDING).delete()
        self.assertContains(self.client.get(DASHBOARD_URL), "No reports waiting")

    def test_recent_changes_name_who_made_them(self):
        StatusHistory.objects.create(incident=self.incident, to_status=Incident.Status.UNCONFIRMED)
        StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.moderator,
        )
        response = self.client.get(DASHBOARD_URL)
        self.assertContains(response, "New incident")
        self.assertContains(response, "Unconfirmed → Confirmed")
        self.assertContains(response, "System")
        self.assertContains(response, "nusrat")

    def test_models_are_still_reachable_from_the_dashboard(self):
        response = self.client.get(DASHBOARD_URL)
        self.assertContains(response, "/admin/core/incident/")
        self.assertContains(response, "/admin/core/repairrecord/")
