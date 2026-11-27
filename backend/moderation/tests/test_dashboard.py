from datetime import timedelta

from django.utils import timezone

from moderation.dashboard import Trend, build_dashboard, last_days, start_of
from moderation.models import AIAnalysis, Review, Status, StatusHistory
from moderation.tests.base import ModerationTestCase, make_incident


class TilesTests(ModerationTestCase):

    def tiles(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 200)
        return {tile["label"]: tile for tile in response.context["tiles"]}

    def value(self, label):
        return self.tiles()[label]["value"]

    def test_review_queue(self):
        self.assertEqual(self.value("Reports to review"), 2)

    def test_waiting_since_before_today(self):
        Review.objects.filter(pk=self.old.pk).update(received_at=start_of(timezone.now()) - timedelta(hours=1))
        self.assertEqual(self.value("Waiting since before today"), 1)

    def test_ai_disagreement_only_counts_reports_still_to_review(self):
        for incident in (self.old, self.checked):
            AIAnalysis.objects.create(incident=incident, status=AIAnalysis.Status.DONE, suggested_category="waterlogging")
        AIAnalysis.objects.create(incident=self.new, status=AIAnalysis.Status.PENDING)
        self.assertEqual(self.value("AI disagrees with the reporter"), 1)

    def test_confirmed_and_on_the_map(self):
        self.assertEqual(self.value("Confirmed, not fixed yet"), 1)
        self.assertEqual(self.value("Incidents on the map"), 3)

    def test_fixed_this_week_counts_recent_resolutions(self):
        now = timezone.now()
        for days_ago in (1, 3, 20):
            StatusHistory.objects.create(
                incident=self.checked, from_status=Status.CONFIRMED, to_status=Status.RESOLVED,
                created_at=now - timedelta(days=days_ago),
            )
        self.assertEqual(self.value("Fixed in the last 7 days"), 2)

    def test_tile_links_open_lists_with_the_same_count(self):
        AIAnalysis.objects.create(incident=self.old, status=AIAnalysis.Status.DONE, suggested_category="waterlogging")
        StatusHistory.objects.create(incident=self.checked, from_status=Status.CONFIRMED, to_status=Status.RESOLVED)
        for label, tile in self.tiles().items():
            if label == "Incidents on the map":
                self.assertEqual(tile["url"], "/admin/map/")
                continue
            with self.subTest(label=label):
                response = self.client.get(tile["url"])
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["cl"].result_count, tile["value"])


class TablesTests(ModerationTestCase):

    def test_waiting_longest_lists_the_oldest_report_first(self):
        rows = self.client.get("/admin/").context["oldest_unconfirmed"]
        self.assertEqual([row["incident"] for row in rows], [self.old, self.new])
        self.assertEqual(rows[0]["ai_check"], {"text": "Not checked", "disagrees": False})

    def test_empty_queue_says_so(self):
        Review.objects.update(status=Status.CONFIRMED)
        self.assertContains(self.client.get("/admin/"), "Nothing waiting.")

    def test_recent_changes_name_who_made_them(self):
        StatusHistory.objects.create(
            incident=self.checked, from_status=Status.UNCONFIRMED, to_status=Status.CONFIRMED, changed_by=self.moderator
        )
        response = self.client.get("/admin/")
        self.assertContains(response, "Nusrat Jahan")
        self.assertContains(response, 'class="rw-pill rw-pill--confirmed"')


class TrendTests(ModerationTestCase):

    def test_compares_the_last_week_with_the_week_before(self):
        trend = Trend([1] * 7 + [2] * 7)
        self.assertEqual((trend.previous, trend.current, trend.change), (7, 14, 100))

    def test_change_is_unknown_without_a_previous_week(self):
        self.assertIsNone(Trend([0] * 7 + [3] * 7).change)

    def test_returns_two_weeks_ending_today(self):
        days = last_days()
        self.assertEqual((len(days), days[-1]), (14, timezone.localdate()))


class BuildDashboardTests(ModerationTestCase):

    def test_queue_and_status_breakdown(self):
        data = build_dashboard()
        self.assertEqual(data["pending_count"], 2)
        self.assertEqual(data["oldest_pending_at"], self.old.review.received_at)
        shares = {row["status"]: row["count"] for row in data["status_breakdown"]}
        self.assertEqual(shares, {"unconfirmed": 2, "confirmed": 1, "rejected": 0, "resolved": 0, "expired": 0})

    def test_new_reports_trend_counts_this_week(self):
        self.assertEqual(build_dashboard()["new_reports"].current, 3)

    def test_reviewed_trend_counts_decisions_on_new_reports(self):
        StatusHistory.objects.create(incident=self.old, from_status=Status.UNCONFIRMED, to_status=Status.REJECTED)
        StatusHistory.objects.create(incident=self.checked, from_status=Status.CONFIRMED, to_status=Status.RESOLVED)
        data = build_dashboard()
        self.assertEqual((data["reviewed"].current, data["resolved"].current), (1, 1))

    def test_rates(self):
        make_incident(status=Status.REJECTED)
        AIAnalysis.objects.create(incident=self.old, status=AIAnalysis.Status.DONE, suggested_category="pothole")
        AIAnalysis.objects.create(incident=self.new, status=AIAnalysis.Status.DONE, suggested_category="pothole")
        data = build_dashboard()
        self.assertEqual(data["ai_agreement"], {"percent": 50, "total": 2})
        self.assertEqual(data["acceptance"], {"percent": 50, "total": 2})

    def test_rates_are_empty_without_data(self):
        self.assertEqual(build_dashboard()["ai_agreement"], {"percent": None, "total": 0})
