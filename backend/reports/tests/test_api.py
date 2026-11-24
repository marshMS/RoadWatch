from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import Incident, StatusHistory
from reports.models import AIAnalysis
from reports.tests.test_admin import ReportAdminTestBase

URL = "/api/moderation/dashboard/"


class DashboardAccessTests(ReportAdminTestBase):

    def test_anonymous_users_are_asked_to_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(URL).status_code, 401)

    def test_citizens_are_refused(self):
        self.client.force_login(self.citizen)
        self.assertEqual(self.client.get(URL).status_code, 403)

    def test_staff_who_are_not_administrators_are_refused(self):
        staff = get_user_model().objects.create_user(
            email="arif@example.com", full_name="Arif Hossain", password="test-pass-123", is_staff=True
        )
        self.client.force_login(staff)
        self.assertEqual(self.client.get(URL).status_code, 403)

    def test_administrators_can_read_it(self):
        self.assertEqual(self.client.get(URL).status_code, 200)

    def test_read_only(self):
        self.assertEqual(self.client.post(URL, {}).status_code, 405)


class DashboardPayloadTests(ReportAdminTestBase):
    """Reports from the base: old pending (5 h ago), accepted (1 h ago), new pending (10 min ago)."""

    def payload(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_queue(self):
        data = self.payload()
        self.assertEqual(data["pending_reports"], 2)
        self.assertIsNotNone(data["oldest_pending_at"])

    def test_weekly_trends_carry_two_weeks_of_daily_counts(self):
        data = self.payload()
        self.assertEqual(len(data["days"]), 14)
        for key in ("new_reports", "reviewed", "new_incidents", "resolved"):
            trend = data[key]
            self.assertEqual(set(trend), {"current", "previous", "change_percent", "daily"})
            self.assertEqual(len(trend["daily"]), 14)
        self.assertEqual(data["new_reports"]["current"], 3)
        self.assertIsNone(data["new_reports"]["change_percent"])

    def test_incidents_by_status(self):
        data = self.payload()
        self.assertEqual(data["incident_total"], 1)
        self.assertEqual(
            data["incidents_by_status"][0],
            {"status": "unconfirmed", "label": "Unconfirmed", "count": 1, "percent": 100},
        )
        self.assertEqual([row["status"] for row in data["incidents_by_status"]], Incident.Status.values)

    def test_rates(self):
        AIAnalysis.objects.create(
            report=self.old_pending, status=AIAnalysis.Status.DONE, suggested_category=self.pothole
        )
        data = self.payload()
        self.assertEqual(data["ai_agreement"], {"percent": 100, "total": 1})
        self.assertEqual(data["acceptance"], {"percent": 100, "total": 1})

    def test_oldest_pending_reports(self):
        reports = self.payload()["oldest_pending"]
        self.assertEqual([r["id"] for r in reports], [self.old_pending.pk, self.new_pending.pk])
        first = reports[0]
        self.assertEqual(first["reference"], f"R-{self.old_pending.pk}")
        self.assertEqual((first["category"], first["category_name"]), ("pothole", "Pothole"))
        self.assertEqual(first["place_name"], "Farmgate")
        self.assertTrue(first["photo"].startswith("http://testserver/media/reports/"))

    def test_pending_report_without_an_incident(self):
        self.old_pending.incident = None
        self.old_pending.save()
        self.assertIsNone(self.payload()["oldest_pending"][0]["place_name"])

    def test_recent_changes_name_who_made_them(self):
        StatusHistory.objects.create(incident=self.incident, to_status=Incident.Status.UNCONFIRMED)
        StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.moderator,
        )
        newest, first = self.payload()["recent_changes"]
        self.assertEqual(
            (newest["incident"], newest["place_name"], newest["from_status"], newest["to_status"], newest["changed_by"]),
            (self.incident.pk, "Farmgate", "unconfirmed", "confirmed", "Nusrat Jahan"),
        )
        self.assertIsNone(first["changed_by"])
        self.assertEqual(first["from_status"], "")


class DashboardQueryTests(ReportAdminTestBase):

    def query_count(self):
        with CaptureQueriesContext(connection) as queries:
            self.client.get(URL)
        return len(queries)

    def test_query_count_does_not_grow_with_rows(self):
        baseline = self.query_count()
        for _ in range(4):
            self.make_report()
            StatusHistory.objects.create(
                incident=self.incident, to_status=Incident.Status.CONFIRMED, changed_by=self.moderator
            )
        self.assertEqual(self.query_count(), baseline)


class DashboardTokenTests(ReportAdminTestBase):
    """The mobile app signs in with a JWT from /api/auth/jwt/create/ instead of a session."""

    def bearer(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.logout()
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    def test_administrator_token_opens_the_dashboard(self):
        self.assertEqual(self.client.get(URL, **self.bearer(self.moderator)).status_code, 200)

    def test_citizen_token_is_refused(self):
        self.assertEqual(self.client.get(URL, **self.bearer(self.citizen)).status_code, 403)

    def test_made_up_token_is_unauthorised(self):
        self.client.logout()
        self.assertEqual(self.client.get(URL, HTTP_AUTHORIZATION="Bearer not-a-token").status_code, 401)
