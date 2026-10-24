from core.models import Category
from reports.tests.test_admin import ReportAdminTestBase

MAP_URL = "/admin/map/"
LEAFLET_JS_SRI = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
LEAFLET_CSS_SRI = "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="


class MapPageAccessTests(ReportAdminTestBase):

    def test_anonymous_users_are_sent_to_login(self):
        self.client.logout()
        response = self.client.get(MAP_URL)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_citizens_are_sent_to_login(self):
        self.client.force_login(self.citizen)
        self.assertEqual(self.client.get(MAP_URL).status_code, 302)


class MapPageTests(ReportAdminTestBase):

    def page(self):
        response = self.client.get(MAP_URL)
        self.assertEqual(response.status_code, 200)
        return response

    def test_loads_leaflet_with_integrity_checks(self):
        response = self.page()
        self.assertContains(response, LEAFLET_JS_SRI)
        self.assertContains(response, LEAFLET_CSS_SRI)
        self.assertContains(response, "roadwatch/map.js")

    def test_map_reads_the_staff_geojson_endpoint(self):
        self.assertContains(self.page(), 'data-source="/api/moderation/map/"')

    def test_filters_offer_every_status_and_category(self):
        Category.objects.create(slug="waterlogging", name="Waterlogging")
        response = self.page()
        for status in ("unconfirmed", "confirmed", "resolved", "expired"):
            self.assertContains(response, f'value="{status}"')
        self.assertContains(response, '<option value="waterlogging">Waterlogging</option>', html=True)
        self.assertContains(response, "Show individual reports")

    def test_page_is_titled(self):
        self.assertContains(self.page(), "<title>Live map |")


class MapNavigationTests(ReportAdminTestBase):

    def test_sidebar_links_to_the_map(self):
        response = self.client.get("/admin/core/incident/")
        self.assertContains(response, 'href="/admin/map/"')

    def test_sidebar_marks_the_map_as_current(self):
        self.assertContains(self.client.get(MAP_URL), 'aria-current="page"')

    def test_dashboard_links_to_the_map(self):
        self.assertContains(self.client.get("/admin/"), 'href="/admin/map/"')

