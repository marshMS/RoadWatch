from datetime import timedelta

from django.utils import timezone

from core.models import Category, Incident, StatusHistory
from reports.dashboard import overview_counts
from reports.models import AIAnalysis, Report
from reports.tests.test_admin import ReportAdminTestBase

DASHBOARD_URL = "/admin/"
DONE = AIAnalysis.Status.DONE


class OverviewTestBase(ReportAdminTestBase):
    """Pins the base reports to known times: one pending from yesterday, the rest from today."""

    def setUp(self):
        super().setUp()
        self.start_of_day = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
        self.place(self.old_pending, self.start_of_day - timedelta(hours=12))
        self.place(self.new_pending, self.start_of_day + timedelta(minutes=1))
        self.place(self.accepted, self.start_of_day + timedelta(minutes=2))
        self.water = Category.objects.create(slug="waterlogging", name="Waterlogging")

    def place(self, report, created_at):
        Report.objects.filter(pk=report.pk).update(created_at=created_at)

    def make_incident(self, status, **fields):
        return Incident.objects.create(**{
            "category": self.pothole,
            "severity": Incident.Severity.LOW,
            "status": status,
            "place_name": "Mirpur 10",
            "latitude": 23.8,
            "longitude": 90.36,
            "first_seen": self.start_of_day,
            "last_seen": self.start_of_day,
            **fields,
        })


class OverviewCountsTests(OverviewTestBase):

    def test_review_queue(self):
        counts = overview_counts()
        self.assertEqual(counts["pending"], 2)
        self.assertEqual(counts["pending_before_today"], 1)
        self.assertEqual(counts["reports_today"], 2)

    def test_ai_disagreement_only_counts_pending_reports(self):
        AIAnalysis.objects.create(report=self.old_pending, status=DONE, suggested_category=self.water)
        AIAnalysis.objects.create(report=self.new_pending, status=DONE, suggested_category=self.pothole)
        AIAnalysis.objects.create(report=self.accepted, status=DONE, suggested_category=self.water)
        self.assertEqual(overview_counts()["ai_disagrees"], 1)

    def test_unfinished_checks_are_not_disagreements(self):
        AIAnalysis.objects.create(report=self.old_pending)
        self.assertEqual(overview_counts()["ai_disagrees"], 0)

    def test_incidents_by_what_needs_doing(self):
        self.make_incident(Incident.Status.CONFIRMED)
        self.make_incident(Incident.Status.CONFIRMED)
        self.make_incident(Incident.Status.EXPIRED)
        counts = overview_counts()
        self.assertEqual(counts["unconfirmed"], 1)
        self.assertEqual(counts["confirmed"], 2)
        self.assertEqual(counts["incidents"], 4)

    def test_fixed_this_week_counts_recent_resolutions(self):
        now = timezone.now()
        resolved = Incident.Status.RESOLVED
        StatusHistory.objects.create(incident=self.incident, to_status=resolved, created_at=now - timedelta(days=2))
        StatusHistory.objects.create(incident=self.incident, to_status=resolved, created_at=now - timedelta(days=9))
        self.assertEqual(overview_counts()["resolved_this_week"], 1)


class DashboardPageTests(OverviewTestBase):

    def dashboard(self):
        response = self.client.get(DASHBOARD_URL)
        self.assertEqual(response.status_code, 200)
        return response

    def test_tiles_link_to_the_matching_lists(self):
        response = self.dashboard()
        for label in (
            "Reports to review", "Waiting since before today", "AI disagrees with the reporter", "Reports today",
            "Incidents to confirm", "Confirmed, not fixed yet", "Fixed in the last 7 days", "Incidents on the map",
        ):
            self.assertContains(response, label)
        for url in (
            "/admin/reports/report/?review_status__exact=pending",
            "/admin/reports/report/?review_status__exact=pending&amp;ai=disagrees",
            "/admin/core/incident/?status__exact=unconfirmed",
            "/admin/core/incident/?status__exact=confirmed",
            "/admin/core/statushistory/?to_status__exact=resolved",
            'href="/admin/map/"',
        ):
            self.assertContains(response, url)

    def test_tile_links_open_lists_with_the_same_count(self):
        tiles = {tile["label"]: tile for tile in self.dashboard().context["tiles"]}
        for label in ("Reports to review", "Waiting since before today", "Reports today"):
            with self.subTest(label=label):
                tile = tiles[label]
                changelist = self.client.get(tile["url"]).context["cl"]
                self.assertEqual(changelist.result_count, tile["value"])

    def test_no_charts_or_trend_arrows(self):
        response = self.dashboard()
        for leftover in ("rw-spark", "rw-donut", "rw-ring", "vs prior week", "Welcome back"):
            self.assertNotContains(response, leftover)

    def test_waiting_longest_lists_the_oldest_pending_report_first(self):
        AIAnalysis.objects.create(report=self.old_pending, status=DONE, suggested_category=self.water, confidence=0.6)
        rows = self.dashboard().context["oldest_pending"]
        self.assertEqual([row["report"].pk for row in rows], [self.old_pending.pk, self.new_pending.pk])
        response = self.dashboard()
        self.assertContains(response, f'href="/admin/reports/report/{self.old_pending.pk}/change/"')
        self.assertContains(response, "Farmgate")
        self.assertContains(response, "Sadia Islam")
        self.assertContains(response, "Suggests Waterlogging")

    def test_empty_queue_says_so(self):
        Report.objects.filter(review_status=Report.ReviewStatus.PENDING).delete()
        self.assertContains(self.dashboard(), "Nothing waiting. New reports appear here as they come in.")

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
        self.assertContains(response, 'class="rw-pill rw-pill--confirmed"')
        self.assertContains(response, "System")
        self.assertContains(response, "Nusrat Jahan")
