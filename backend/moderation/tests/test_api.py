from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework_simplejwt.tokens import RefreshToken

from moderation.models import Status, StatusHistory
from moderation.tests.base import ModerationTestCase, make_incident, make_user

DASHBOARD_URL = "/api/moderation/dashboard/"
MAP_URL = "/api/moderation/map/"


class AccessTests(ModerationTestCase):

    def test_anonymous_users_are_asked_to_sign_in(self):
        self.client.logout()
        for url in (DASHBOARD_URL, MAP_URL):
            self.assertEqual(self.client.get(url).status_code, 401, url)

    def test_citizens_and_staff_are_refused(self):
        for user in (self.citizen, make_user("arif@example.com", "Arif Hossain", is_staff=True)):
            self.client.force_login(user)
            for url in (DASHBOARD_URL, MAP_URL):
                self.assertEqual(self.client.get(url).status_code, 403, url)

    def test_read_only(self):
        self.assertEqual(self.client.post(DASHBOARD_URL, {}).status_code, 405)

    def bearer(self, user):
        self.client.logout()
        return {"HTTP_AUTHORIZATION": f"Bearer {RefreshToken.for_user(user).access_token}"}

    def test_mobile_app_signs_in_with_a_token(self):
        self.assertEqual(self.client.get(DASHBOARD_URL, **self.bearer(self.moderator)).status_code, 200)
        self.assertEqual(self.client.get(DASHBOARD_URL, **self.bearer(self.citizen)).status_code, 403)

    def test_made_up_token_is_unauthorised(self):
        self.client.logout()
        self.assertEqual(self.client.get(DASHBOARD_URL, HTTP_AUTHORIZATION="Bearer not-a-token").status_code, 401)


class DashboardPayloadTests(ModerationTestCase):

    def payload(self):
        response = self.client.get(DASHBOARD_URL)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_queue_and_trends(self):
        data = self.payload()
        self.assertEqual(data["pending_reports"], 2)
        self.assertEqual(len(data["new_reports"]["daily"]), 14)
        self.assertEqual(data["new_reports"]["current"], 3)

    def test_oldest_pending(self):
        first = self.payload()["oldest_pending"][0]
        self.assertEqual(
            (first["id"], first["title"], first["category_name"]),
            (self.old.pk, "Pothole at Farmgate", "Pothole"),
        )

    def test_recent_changes_name_who_made_them(self):
        StatusHistory.objects.create(
            incident=self.old, from_status=Status.UNCONFIRMED, to_status=Status.CONFIRMED, changed_by=self.moderator
        )
        change = self.payload()["recent_changes"][0]
        self.assertEqual((change["title"], change["changed_by"]), ("Pothole at Farmgate", "Nusrat Jahan"))

    def test_query_count_does_not_grow_with_rows(self):
        def query_count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(DASHBOARD_URL)
            return len(queries)

        baseline = query_count()
        for _ in range(4):
            incident = make_incident()
            StatusHistory.objects.create(incident=incident, from_status=Status.UNCONFIRMED, to_status=Status.CONFIRMED)
        self.assertEqual(query_count(), baseline)


class MapPayloadTests(ModerationTestCase):

    def features(self):
        response = self.client.get(MAP_URL)
        self.assertEqual(response.status_code, 200)
        return {feature["properties"]["id"]: feature for feature in response.json()["features"]}

    def test_every_incident_is_a_point(self):
        features = self.features()
        self.assertEqual(set(features), {self.old.pk, self.checked.pk, self.new.pk})
        self.assertEqual(features[self.checked.pk]["geometry"], {"type": "Point", "coordinates": [90.3934, 23.7511]})

    def test_properties_colour_and_size_the_dot(self):
        props = self.features()[self.checked.pk]["properties"]
        self.assertEqual(
            (props["status"], props["status_label"], props["severity"], props["severity_label"], props["category_name"]),
            ("confirmed", "Confirmed", 3, "High", "Pothole"),
        )
        self.assertEqual(props["admin_url"], f"/admin/core/incident/{self.checked.pk}/change/")

    def test_severity_is_empty_until_a_moderator_sets_it(self):
        props = self.features()[self.new.pk]["properties"]
        self.assertEqual((props["severity"], props["severity_label"]), (None, None))

    def test_query_count_does_not_grow_with_rows(self):
        def query_count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(MAP_URL)
            return len(queries)

        baseline = query_count()
        for _ in range(4):
            make_incident()
        self.assertEqual(query_count(), baseline)
