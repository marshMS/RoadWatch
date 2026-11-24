from django.test import SimpleTestCase

from core.models import Incident, StatusHistory
from reports.models import AIAnalysis, Report
from reports.templatetags.moderation import _tone
from reports.tests.test_admin import ReportAdminTestBase

DASHBOARD_URL = "/admin/"


class ToneTests(SimpleTestCase):

    def test_rising_good_news_is_good(self):
        self.assertEqual(_tone(12, up_is_good=True), "good")

    def test_falling_good_news_is_bad(self):
        self.assertEqual(_tone(-12, up_is_good=True), "bad")

    def test_no_change_or_no_opinion_is_neutral(self):
        self.assertEqual(_tone(0, up_is_good=True), "neutral")
        self.assertEqual(_tone(None, up_is_good=True), "neutral")
        self.assertEqual(_tone(40, up_is_good=None), "neutral")


class DashboardPageTests(ReportAdminTestBase):
    """Reports from the base: old pending (5 h ago), accepted (1 h ago), new pending (10 min ago)."""

    def dashboard(self):
        response = self.client.get(DASHBOARD_URL)
        self.assertEqual(response.status_code, 200)
        return response

    def test_welcome_card_points_to_the_queue(self):
        response = self.dashboard()
        self.assertContains(response, '<p class="rw-hero">2</p>', html=True)
        self.assertContains(response, "reports are waiting for review")
        self.assertContains(response, "/admin/reports/report/?review_status__exact=pending")

    def test_welcome_card_when_the_queue_is_clear(self):
        Report.objects.filter(review_status=Report.ReviewStatus.PENDING).delete()
        self.assertContains(self.dashboard(), "The review queue is clear")

    def test_shows_the_four_weekly_tiles(self):
        response = self.dashboard()
        for label in ("New reports", "Reviewed", "New incidents", "Resolved"):
            self.assertContains(response, label)
        self.assertContains(response, "/admin/core/incident/?status__exact=resolved")

    def test_status_legend_lists_every_status_with_its_share(self):
        response = self.dashboard()
        for label in Incident.Status.labels:
            self.assertContains(response, label)
        self.assertContains(response, "100%")

    def test_activity_chart_has_a_table_view(self):
        response = self.dashboard()
        self.assertContains(response, "Show as table")
        self.assertEqual(response.content.decode().count('class="rw-table-row"'), 14)

    def test_rates_show_percent_or_no_data(self):
        response = self.dashboard()
        self.assertContains(response, "of 1 reviewed report")
        self.assertContains(response, "No finished checks yet")

    def test_ai_rate_appears_once_checks_finish(self):
        AIAnalysis.objects.create(
            report=self.old_pending, status=AIAnalysis.Status.DONE, suggested_category=self.pothole
        )
        self.assertContains(self.dashboard(), "of 1 finished check")

    def test_lists_pending_reports_with_their_place(self):
        response = self.dashboard()
        self.assertContains(response, f"/admin/reports/report/{self.old_pending.pk}/change/")
        self.assertContains(response, "Farmgate")

    def test_recent_changes_name_who_made_them(self):
        StatusHistory.objects.create(incident=self.incident, to_status=Incident.Status.UNCONFIRMED)
        StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.moderator,
        )
        response = self.dashboard()
        self.assertContains(response, "New incident")
        self.assertContains(response, "Unconfirmed → Confirmed")
        self.assertContains(response, "System")
        self.assertContains(response, "Nusrat Jahan")

    def test_sidebar_keeps_every_model_reachable(self):
        response = self.dashboard()
        self.assertContains(response, 'id="nav-sidebar"')
        self.assertContains(response, "/admin/core/repairrecord/")
