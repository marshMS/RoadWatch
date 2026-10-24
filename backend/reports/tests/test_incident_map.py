from reports.tests.test_admin import ReportAdminTestBase
from reports.tests.test_map_page import LEAFLET_JS_SRI


class IncidentMiniMapTests(ReportAdminTestBase):

    def map_data(self):
        response = self.client.get(f"/admin/core/incident/{self.incident.pk}/change/")
        self.assertContains(response, 'id="rw-incident-map"')
        self.assertContains(response, 'id="incident-map-data"')
        self.assertContains(response, LEAFLET_JS_SRI)
        return response.context["map_points"]

    def test_incident_page_maps_the_incident_and_its_reports(self):
        data = self.map_data()
        self.assertEqual(data["incident"]["status"], "unconfirmed")
        self.assertEqual((data["incident"]["lat"], data["incident"]["lng"]), (23.7577, 90.3897))
        self.assertEqual(
            sorted(r["reference"] for r in data["reports"]),
            sorted(f"R-{r.pk}" for r in (self.old_pending, self.accepted, self.new_pending)),
        )

    def test_report_points_carry_their_review_and_link(self):
        report = next(r for r in self.map_data()["reports"] if r["reference"] == f"R-{self.accepted.pk}")
        self.assertEqual(report["review_label"], "Accepted")
        self.assertEqual(report["url"], f"/admin/reports/report/{self.accepted.pk}/change/")
