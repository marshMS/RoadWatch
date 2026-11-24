from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext

from core.models import Incident
from reports.models import Report
from reports.tests.test_admin import ReportAdminTestBase

URL = "/api/moderation/map/"


class MapAccessTests(ReportAdminTestBase):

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


class MapPayloadTests(ReportAdminTestBase):
    """One incident at Farmgate and three reports: old pending, accepted, new pending."""

    def features(self, kind):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["type"], "FeatureCollection")
        return [f for f in data["features"] if f["properties"]["kind"] == kind]

    def test_every_incident_is_a_point(self):
        (feature,) = self.features("incident")
        self.assertEqual(feature["geometry"], {"type": "Point", "coordinates": [90.3897, 23.7577]})

    def test_incident_properties(self):
        props = self.features("incident")[0]["properties"]
        self.assertEqual(props["id"], self.incident.pk)
        self.assertEqual(props["place_name"], "Farmgate")
        self.assertEqual((props["category"], props["category_name"]), ("pothole", "Pothole"))
        self.assertEqual((props["status"], props["status_label"]), ("unconfirmed", "Unconfirmed"))
        self.assertEqual((props["severity"], props["severity_label"]), (2, "Medium"))
        self.assertEqual(props["admin_url"], f"/admin/core/incident/{self.incident.pk}/change/")

    def test_every_status_is_included(self):
        self.incident.status = Incident.Status.EXPIRED
        self.incident.save()
        self.assertEqual(self.features("incident")[0]["properties"]["status"], "expired")

    def test_every_report_is_a_point_with_its_review(self):
        reports = self.features("report")
        self.assertEqual(len(reports), 3)
        accepted = next(f for f in reports if f["properties"]["id"] == self.accepted.pk)
        props = accepted["properties"]
        self.assertEqual(props["reference"], f"R-{self.accepted.pk}")
        self.assertEqual((props["review_status"], props["review_label"]), ("accepted", "Accepted"))
        self.assertEqual(props["incident_id"], self.incident.pk)
        self.assertTrue(props["photo"].startswith("http://testserver/media/reports/"))
        self.assertEqual(props["admin_url"], f"/admin/reports/report/{self.accepted.pk}/change/")

    def test_reports_without_an_incident_are_still_mapped(self):
        Report.objects.filter(pk=self.old_pending.pk).update(incident=None)
        loose = next(f for f in self.features("report") if f["properties"]["id"] == self.old_pending.pk)
        self.assertIsNone(loose["properties"]["incident_id"])

    def test_query_count_does_not_grow_with_rows(self):
        def count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(URL)
            return len(queries)

        baseline = count()
        for _ in range(5):
            self.make_report()
        self.assertEqual(count(), baseline)
