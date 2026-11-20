from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from core.models import Category, Incident
from maps.management.commands.seed_map_demo import OFFSET, PLACES

# Must match the values the seed command uses
NSU_LAT = 23.815
NSU_LNG = 90.426
SPREAD = 0.02

URL = "/api/incidents/"

@override_settings(DEBUG=True)
class SeedMapDemoTests(TestCase):

    def run_seed(self):
        call_command("seed_map_demo", stdout=StringIO())

    def test_creates_thirty_incidents(self):
        self.run_seed()
        self.assertEqual(Incident.objects.count(), 30)

    def test_running_twice_does_not_duplicate(self):
        self.run_seed()
        self.run_seed()
        self.assertEqual(Incident.objects.count(), 30)
        self.assertEqual(Category.objects.count(), 6)

    def test_every_status_appears(self):
        self.run_seed()
        found = set(Incident.objects.values_list("status", flat=True))
        self.assertEqual(found, set(Incident.Status.values))

    def test_every_severity_appears(self):
        self.run_seed()
        found = set(Incident.objects.values_list("severity", flat=True))
        self.assertEqual(found, set(Incident.Severity.values))

    def test_unconfirmed_incidents_have_one_report(self):
        self.run_seed()
        wrong = Incident.objects.filter(
            status=Incident.Status.UNCONFIRMED
        ).exclude(report_count=1)
        self.assertEqual(wrong.count(), 0)

    @override_settings(DEBUG=False)
    def test_refuses_without_debug(self):
        with self.assertRaises(CommandError):
            self.run_seed()


class IncidentListApiTests(TestCase):

    def test_empty_database_returns_empty_feature_collection(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["type"], "FeatureCollection")
        self.assertEqual(data["features"], [])

    @override_settings(DEBUG=True)
    def test_returns_all_seeded_incidents(self):
        call_command("seed_map_demo", stdout=StringIO())
        data = self.client.get(URL).json()
        self.assertEqual(len(data["features"]), 30)

    def test_coordinates_are_longitude_then_latitude(self):
        category = Category.objects.create(slug="pothole", name="Pothole")
        now = timezone.now()
        incident = Incident.objects.create(
            category=category,
            severity=Incident.Severity.MEDIUM,
            latitude=23.815,
            longitude=90.426,
            first_seen=now,
            last_seen=now,
        )
        feature = self.client.get(URL).json()["features"][0]
        self.assertEqual(feature["type"], "Feature")
        self.assertEqual(feature["id"], incident.id)
        self.assertEqual(feature["geometry"]["type"], "Point")
        # GeoJSON order: [longitude, latitude]
        self.assertEqual(feature["geometry"]["coordinates"], [90.426, 23.815])

    def test_properties_include_slug_and_labels(self):
        category = Category.objects.create(slug="pothole", name="Pothole")
        now = timezone.now()
        Incident.objects.create(
            category=category,
            severity=Incident.Severity.HIGH,
            status=Incident.Status.CONFIRMED,
            latitude=23.815,
            longitude=90.426,
            first_seen=now,
            last_seen=now,
        )
        props = self.client.get(URL).json()["features"][0]["properties"]
        self.assertEqual(props["category"], "pothole")
        self.assertEqual(props["category_name"], "Pothole")
        self.assertEqual(props["severity"], 3)
        self.assertEqual(props["severity_label"], "High")
        self.assertEqual(props["status"], "confirmed")
        self.assertEqual(props["status_label"], "Confirmed")

class IncidentFilterTests(TestCase):
    # The test area box; d is placed well outside it
    BOX = "min_lat=23.80&max_lat=23.83&min_lng=90.41&max_lng=90.44"

    @classmethod
    def setUpTestData(cls):
        pothole = Category.objects.create(slug="pothole", name="Pothole")
        water = Category.objects.create(slug="waterlogging", name="Waterlogging")
        digging = Category.objects.create(slug="road_digging", name="Road Digging")
        now = timezone.now()

        def make(category, severity, status, lat, lng, seen_ago):
            seen = now - seen_ago
            return Incident.objects.create(
                category=category,
                severity=severity,
                status=status,
                latitude=lat,
                longitude=lng,
                first_seen=seen,
                last_seen=seen,
            )

        S, St = Incident.Severity, Incident.Status
        cls.a = make(pothole, S.LOW, St.UNCONFIRMED, 23.815, 90.426, timedelta(hours=1))
        cls.b = make(pothole, S.HIGH, St.CONFIRMED, 23.812, 90.430, timedelta(days=3))
        cls.c = make(water, S.MEDIUM, St.CONFIRMED, 23.818, 90.422, timedelta(hours=2))
        cls.d = make(digging, S.HIGH, St.RESOLVED, 23.900, 90.500, timedelta(hours=1))
        cls.e = make(water, S.LOW, St.EXPIRED, 23.820, 90.428, timedelta(days=5))

    def ids(self, query=""):
        """GET the API with a query string; return the set of incident IDs."""
        response = self.client.get(f"{URL}?{query}")
        self.assertEqual(response.status_code, 200)
        return {feature["id"] for feature in response.json()["features"]}

    def expect(self, *incidents):
        return {incident.id for incident in incidents}

    def test_no_filters_returns_everything(self):
        self.assertEqual(self.ids(), self.expect(self.a, self.b, self.c, self.d, self.e))

    def test_one_category(self):
        self.assertEqual(self.ids("category=pothole"), self.expect(self.a, self.b))

    def test_two_categories(self):
        self.assertEqual(
            self.ids("category=pothole,waterlogging"),
            self.expect(self.a, self.b, self.c, self.e),
        )

    def test_unknown_category_returns_nothing(self):
        self.assertEqual(self.ids("category=volcano"), set())

    def test_one_status(self):
        self.assertEqual(self.ids("status=confirmed"), self.expect(self.b, self.c))

    def test_two_statuses(self):
        self.assertEqual(
            self.ids("status=unconfirmed,confirmed"),
            self.expect(self.a, self.b, self.c),
        )

    def test_min_severity(self):
        self.assertEqual(self.ids("min_severity=3"), self.expect(self.b, self.d))

    def test_since_hours(self):
        # Only incidents seen within the last 24 hours
        self.assertEqual(self.ids("since_hours=24"), self.expect(self.a, self.c, self.d))

    def test_area_box(self):
        self.assertEqual(self.ids(self.BOX), self.expect(self.a, self.b, self.c, self.e))

    def test_filters_combine(self):
        self.assertEqual(
            self.ids("category=pothole&min_severity=2"),
            self.expect(self.b),
        )

    def test_invalid_value_returns_400(self):
        response = self.client.get(f"{URL}?min_severity=abc")
        self.assertEqual(response.status_code, 400)


class IncidentDetailApiTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(slug="pothole", name="Pothole")
        now = timezone.now()
        cls.incident = Incident.objects.create(
            category=category,
            severity=Incident.Severity.HIGH,
            status=Incident.Status.CONFIRMED,
            place_name="Bashundhara Gate 2",
            latitude=23.815,
            longitude=90.426,
            first_seen=now,
            last_seen=now,
        )

    def test_known_id_returns_that_incident(self):
        response = self.client.get(f"{URL}{self.incident.id}/")
        self.assertEqual(response.status_code, 200)
        feature = response.json()
        self.assertEqual(feature["type"], "Feature")
        self.assertEqual(feature["id"], self.incident.id)
        self.assertEqual(feature["geometry"]["coordinates"], [90.426, 23.815])
        self.assertEqual(feature["properties"]["place_name"], "Bashundhara Gate 2")

    def test_detail_matches_list_item(self):
        # The detail and the list must describe an incident identically
        detail = self.client.get(f"{URL}{self.incident.id}/").json()
        list_item = self.client.get(URL).json()["features"][0]
        self.assertEqual(detail, list_item)

    def test_unknown_id_returns_404(self):
        response = self.client.get(f"{URL}999999/")
        self.assertEqual(response.status_code, 404)

    def test_non_numeric_id_returns_404(self):
        response = self.client.get(f"{URL}abc/")
        self.assertEqual(response.status_code, 404)

@override_settings(DEBUG=True)
class SeedPlaceLocationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_map_demo")

    def test_every_place_name_is_a_known_place(self):
        known_names = {name for name, _, _ in PLACES}
        for incident in Incident.objects.all():
            with self.subTest(incident=incident.id):
                self.assertIn(incident.place_name, known_names)

    def test_every_incident_is_near_its_named_place(self):
        coords = {name: (lat, lng) for name, lat, lng in PLACES}
        for incident in Incident.objects.all():
            base_lat, base_lng = coords[incident.place_name]
            with self.subTest(incident=incident.id):
                self.assertLessEqual(abs(incident.latitude - base_lat), OFFSET)
                self.assertLessEqual(abs(incident.longitude - base_lng), OFFSET)