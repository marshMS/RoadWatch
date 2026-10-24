from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from core.models import Category, Incident

ADMIN_URL = "/admin/"
CATEGORY_URL = "/admin/core/category/"
INCIDENT_URL = "/admin/core/incident/"


class AdminTestBase(TestCase):
    """
    Two categories and three incidents with known values:

        a  pothole       LOW     unconfirmed  Notun Bazar
        b  pothole       HIGH    confirmed    Kuril Flyover
        c  waterlogging  MEDIUM  confirmed    Badda
    """

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="moderator", email="moderator@example.com", password="test-pass-123"
        )
        cls.pothole = Category.objects.create(slug="pothole", name="Pothole")
        cls.water = Category.objects.create(slug="waterlogging", name="Waterlogging")
        now = timezone.now()

        def make(category, severity, status, place):
            return Incident.objects.create(
                category=category,
                severity=severity,
                status=status,
                place_name=place,
                latitude=23.815,
                longitude=90.426,
                first_seen=now - timedelta(hours=2),
                last_seen=now - timedelta(hours=1),
            )

        S, St = Incident.Severity, Incident.Status
        cls.a = make(cls.pothole, S.LOW, St.UNCONFIRMED, "Notun Bazar")
        cls.b = make(cls.pothole, S.HIGH, St.CONFIRMED, "Kuril Flyover")
        cls.c = make(cls.water, S.MEDIUM, St.CONFIRMED, "Badda")

    def setUp(self):
        self.client.force_login(self.admin_user)

    def changelist_ids(self, url, query=""):
        """GET an admin changelist; return the set of object IDs it shows."""
        response = self.client.get(f"{url}?{query}")
        self.assertEqual(response.status_code, 200)
        return {obj.id for obj in response.context["cl"].result_list}

    def run_action(self, action, *incidents):
        return self.client.post(
            INCIDENT_URL,
            {"action": action, "_selected_action": [i.id for i in incidents]},
            follow=True,
        )


class AdminAccessTests(AdminTestBase):

    def test_anonymous_user_is_sent_to_login(self):
        self.client.logout()
        response = self.client.get(ADMIN_URL)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_non_staff_user_is_sent_to_login(self):
        user = get_user_model().objects.create_user(username="citizen", password="test-pass-123")
        self.client.force_login(user)
        response = self.client.get(ADMIN_URL)
        self.assertEqual(response.status_code, 302)

    def test_site_is_branded(self):
        response = self.client.get(ADMIN_URL)
        self.assertContains(response, "RoadWatch Dhaka")

    def test_index_lists_categories_and_incidents(self):
        response = self.client.get(ADMIN_URL)
        self.assertContains(response, CATEGORY_URL)
        self.assertContains(response, INCIDENT_URL)


class CategoryAdminTests(AdminTestBase):

    def test_changelist_shows_incident_count(self):
        response = self.client.get(CATEGORY_URL)
        self.assertEqual(response.status_code, 200)
        counts = {c.slug: c.incident_count for c in response.context["cl"].result_list}
        self.assertEqual(counts, {"pothole": 2, "waterlogging": 1})

    def test_search_by_name(self):
        self.assertEqual(self.changelist_ids(CATEGORY_URL, "q=water"), {self.water.id})

    def test_add_form_loads(self):
        response = self.client.get(f"{CATEGORY_URL}add/")
        self.assertEqual(response.status_code, 200)


class IncidentAdminListTests(AdminTestBase):

    def test_changelist_shows_every_incident(self):
        self.assertEqual(self.changelist_ids(INCIDENT_URL), {self.a.id, self.b.id, self.c.id})

    def test_filter_by_status(self):
        self.assertEqual(
            self.changelist_ids(INCIDENT_URL, "status__exact=confirmed"), {self.b.id, self.c.id}
        )

    def test_filter_by_category(self):
        self.assertEqual(
            self.changelist_ids(INCIDENT_URL, f"category__id__exact={self.water.id}"), {self.c.id}
        )

    def test_filter_by_severity(self):
        self.assertEqual(self.changelist_ids(INCIDENT_URL, "severity__exact=3"), {self.b.id})

    def test_search_by_place_name(self):
        self.assertEqual(self.changelist_ids(INCIDENT_URL, "q=kuril"), {self.b.id})

    def test_search_by_category_name(self):
        self.assertEqual(self.changelist_ids(INCIDENT_URL, "q=waterlogging"), {self.c.id})

    def test_change_form_loads(self):
        response = self.client.get(f"{INCIDENT_URL}{self.a.id}/change/")
        self.assertEqual(response.status_code, 200)

    def test_activity_fields_cannot_be_edited(self):
        response = self.client.get(f"{INCIDENT_URL}{self.a.id}/change/")
        form_fields = response.context["adminform"].form.fields
        for name in ("report_count", "first_seen", "last_seen"):
            self.assertNotIn(name, form_fields)

    def test_incidents_cannot_be_added_by_hand(self):
        response = self.client.get(f"{INCIDENT_URL}add/")
        self.assertEqual(response.status_code, 403)


class IncidentAdminActionTests(AdminTestBase):

    def status_of(self, incident):
        incident.refresh_from_db()
        return incident.status

    def test_mark_confirmed(self):
        self.run_action("mark_confirmed", self.a)
        self.assertEqual(self.status_of(self.a), Incident.Status.CONFIRMED)

    def test_mark_resolved(self):
        self.run_action("mark_resolved", self.b, self.c)
        self.assertEqual(self.status_of(self.b), Incident.Status.RESOLVED)
        self.assertEqual(self.status_of(self.c), Incident.Status.RESOLVED)

    def test_mark_expired(self):
        self.run_action("mark_expired", self.a)
        self.assertEqual(self.status_of(self.a), Incident.Status.EXPIRED)

    def test_action_leaves_unselected_incidents_alone(self):
        self.run_action("mark_resolved", self.a)
        self.assertEqual(self.status_of(self.b), Incident.Status.CONFIRMED)
        self.assertEqual(self.status_of(self.c), Incident.Status.CONFIRMED)

    def test_action_reports_how_many_changed(self):
        response = self.run_action("mark_resolved", self.b, self.c)
        self.assertContains(response, "2 incidents marked as Resolved.")

    def test_action_skips_incidents_already_in_that_status(self):
        response = self.run_action("mark_confirmed", self.a, self.b)
        self.assertContains(response, "1 incident marked as Confirmed.")
