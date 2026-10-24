from datetime import datetime, timedelta, timezone as dt_timezone

from django.test import SimpleTestCase

from core.models import Incident, StatusHistory
from reports.dashboard import TREND_DAYS, Trend, build_dashboard, daily_counts, last_days
from reports.models import AIAnalysis, Report
from reports.tests.test_admin import ReportAdminTestBase

NOW = datetime(2026, 10, 24, 12, 0, tzinfo=dt_timezone.utc)


class TrendTests(SimpleTestCase):

    def test_compares_the_last_week_with_the_week_before(self):
        trend = Trend([1] * 7 + [2] * 7)
        self.assertEqual((trend.current, trend.previous, trend.change), (14, 7, 100))

    def test_change_is_unknown_without_a_previous_week(self):
        self.assertIsNone(Trend([0] * 7 + [3] * 7).change)

    def test_drops_are_negative(self):
        self.assertEqual(Trend([4] * 7 + [1] * 7).change, -75)


class LastDaysTests(SimpleTestCase):

    def test_returns_two_weeks_ending_today(self):
        days = last_days(NOW)
        self.assertEqual(len(days), TREND_DAYS)
        self.assertEqual(days[-1], NOW.date())
        self.assertEqual(days[0], NOW.date() - timedelta(days=TREND_DAYS - 1))


class DashboardDataTests(ReportAdminTestBase):
    """Reports from the base: old pending (5 h ago), accepted (1 h ago), new pending (10 min ago)."""

    def test_daily_counts_line_up_with_the_days(self):
        days = last_days(NOW)
        self.make_report(created_at=NOW - timedelta(days=3))
        self.make_report(created_at=NOW - timedelta(days=30))
        counts = daily_counts(Report.objects.filter(created_at__lte=NOW - timedelta(days=1)), "created_at", days)
        self.assertEqual(len(counts), TREND_DAYS)
        self.assertEqual(counts[days.index((NOW - timedelta(days=3)).date())], 1)
        self.assertEqual(sum(counts), 1)

    def test_pending_queue_reports_count_and_oldest(self):
        data = build_dashboard()
        self.assertEqual(data["pending_count"], 2)
        self.assertEqual(data["oldest_pending_at"], self.old_pending.created_at)

    def test_new_reports_trend_counts_this_week(self):
        self.assertEqual(build_dashboard()["new_reports"].current, 3)

    def test_resolved_trend_counts_resolutions(self):
        StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.CONFIRMED,
            to_status=Incident.Status.RESOLVED,
        )
        self.assertEqual(build_dashboard()["resolved"].current, 1)

    def test_status_breakdown_covers_every_status_with_shares(self):
        breakdown = build_dashboard()["status_breakdown"]
        self.assertEqual([row["status"] for row in breakdown], Incident.Status.values)
        self.assertEqual([row["count"] for row in breakdown], [1, 0, 0, 0])
        self.assertEqual(breakdown[0]["percent"], 100)

    def test_ai_agreement_rate(self):
        AIAnalysis.objects.create(
            report=self.old_pending, status=AIAnalysis.Status.DONE, suggested_category=self.pothole
        )
        AIAnalysis.objects.create(report=self.new_pending, status=AIAnalysis.Status.DONE, suggested_category=None)
        AIAnalysis.objects.create(report=self.accepted, status=AIAnalysis.Status.FAILED)
        self.assertEqual(build_dashboard()["ai_agreement"], {"percent": 50, "total": 2})

    def test_acceptance_rate_ignores_pending_reports(self):
        self.make_report(review_status=Report.ReviewStatus.REJECTED)
        self.assertEqual(build_dashboard()["acceptance"], {"percent": 50, "total": 2})

    def test_rates_are_empty_without_data(self):
        Report.objects.all().delete()
        data = build_dashboard()
        self.assertEqual(data["ai_agreement"], {"percent": None, "total": 0})
        self.assertEqual(data["acceptance"], {"percent": None, "total": 0})
