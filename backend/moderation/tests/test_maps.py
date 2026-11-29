from core.models import Incident
from moderation.models import Status
from moderation.tests.base import ModerationTestCase, make_incident

MAP_URL = "/admin/map/"
LEAFLET_JS_SRI = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
LEAFLET_CSS_SRI = "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="


class LiveMapTests(ModerationTestCase):

    def page(self):
        response = self.client.get(MAP_URL)
        self.assertEqual(response.status_code, 200)
        return response

    def test_citizens_are_sent_to_login(self):
        self.client.force_login(self.citizen)
        self.assertEqual(self.client.get(MAP_URL).status_code, 302)

    def test_loads_leaflet_with_integrity_checks(self):
        response = self.page()
        self.assertContains(response, LEAFLET_JS_SRI)
        self.assertContains(response, LEAFLET_CSS_SRI)
        self.assertContains(response, "roadwatch/map.js")

    def test_map_reads_the_administrator_geojson_endpoint(self):
        self.assertContains(self.page(), 'data-source="/api/moderation/map/"')

    def test_filters_offer_every_status_and_category(self):
        response = self.page()
        for value, label in [*Status.choices, *Incident.Category.choices]:
            self.assertContains(response, f'value="{value}"')

    def test_sidebar_marks_the_map_as_current(self):
        self.assertContains(self.page(), f'href="{MAP_URL}" aria-current="page"')


class IncidentMapTests(ModerationTestCase):

    def map_points(self, incident):
        response = self.client.get(f"/admin/core/incident/{incident.pk}/change/")
        self.assertContains(response, 'id="rw-incident-map"')
        return response.context["map_points"]

    def test_maps_the_incident(self):
        points = self.map_points(self.checked)
        self.assertEqual(
            points["incident"],
            {
                "lat": 23.7511, "lng": 90.3934, "title": "Pothole at Karwan Bazar", "status": "confirmed",
                "status_label": "Confirmed", "severity": 3, "url": f"/admin/core/incident/{self.checked.pk}/change/",
            },
        )

    def test_shows_other_reports_close_enough_to_be_the_same_problem(self):
        # About 100 m north of Farmgate, then Karwan Bazar about 800 m away
        close = make_incident("Pothole by the footbridge", place=(23.7586, 90.3897))
        nearby = {point["title"] for point in self.map_points(self.old)["nearby"]}
        self.assertEqual(nearby, {"Water at Farmgate", close.title})

    def test_says_when_nothing_is_nearby(self):
        self.assertContains(
            self.client.get(f"/admin/core/incident/{self.checked.pk}/change/"), "No other reports within 300 m."
        )
