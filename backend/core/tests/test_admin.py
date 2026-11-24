from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models.fields.files import FieldFile
from django.test import TestCase
from django.utils import timezone

from core.models import Category, Incident, RepairRecord, StatusHistory

ADMIN_URL = "/admin/"
CATEGORY_URL = "/admin/core/category/"
INCIDENT_URL = "/admin/core/incident/"
HISTORY_URL = "/admin/core/statushistory/"
REPAIR_URL = "/admin/core/repairrecord/"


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
            email="moderator@example.com", full_name="Moderator", password="test-pass-123"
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

    def change_form_data(self, url):
        """POST data that re-submits a change form, inlines included, unchanged."""
        response = self.client.get(url)
        forms = [response.context["adminform"].form]
        data = {}
        for inline in response.context["inline_admin_formsets"]:
            formset = inline.formset
            data.update({f"{formset.prefix}-{k}": v for k, v in formset.management_form.initial.items()})
            forms += formset.initial_forms
        for form in forms:
            for name, field in form.fields.items():
                value = form.initial.get(name, field.initial)
                # Empty file fields are left out, as a browser would
                if value is not None and not (isinstance(value, FieldFile) and not value):
                    data[form.add_prefix(name)] = getattr(value, "pk", value)
        return data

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
        user = get_user_model().objects.create_user(email="citizen@example.com", full_name="Citizen", password="test-pass-123")
        self.client.force_login(user)
        response = self.client.get(ADMIN_URL)
        self.assertEqual(response.status_code, 302)

    def test_staff_who_are_not_administrators_are_refused(self):
        staff = get_user_model().objects.create_user(
            email="helper@example.com", full_name="Helper", password="test-pass-123", is_staff=True
        )
        self.client.force_login(staff)
        for url in (ADMIN_URL, INCIDENT_URL, "/admin/map/"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn("/admin/login/", response["Location"], url)

    def test_staff_who_are_not_administrators_cannot_sign_in(self):
        get_user_model().objects.create_user(
            email="helper@example.com", full_name="Helper", password="test-pass-123", is_staff=True
        )
        self.client.logout()
        response = self.client.post(
            "/admin/login/", {"username": "helper@example.com", "password": "test-pass-123", "next": ADMIN_URL}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only administrators can sign in here.")

    def test_administrators_can_sign_in(self):
        self.client.logout()
        response = self.client.post(
            "/admin/login/", {"username": "moderator@example.com", "password": "test-pass-123", "next": ADMIN_URL}
        )
        self.assertRedirects(response, ADMIN_URL, fetch_redirect_response=False)

    def test_users_are_in_the_admin_but_groups_are_not(self):
        response = self.client.get(ADMIN_URL)
        self.assertContains(response, "/admin/users/user/")
        self.assertNotContains(response, "/admin/auth/group/")
        self.assertEqual(self.client.get("/admin/users/user/").status_code, 200)
        self.assertEqual(self.client.get("/admin/auth/group/").status_code, 404)

    def test_home_address_redirects_to_the_admin(self):
        self.client.logout()
        response = self.client.get("/")
        self.assertRedirects(response, ADMIN_URL, fetch_redirect_response=False)

    def test_site_is_branded(self):
        response = self.client.get(ADMIN_URL)
        self.assertContains(response, "RoadWatch Dhaka")

    def test_every_admin_page_loads_the_roadwatch_theme(self):
        for url in (ADMIN_URL, INCIDENT_URL, f"{INCIDENT_URL}{self.a.id}/change/"):
            self.assertContains(self.client.get(url), "roadwatch/admin.css")

    def test_login_page_uses_the_theme_too(self):
        self.client.logout()
        self.assertContains(self.client.get("/admin/login/"), "roadwatch/admin.css")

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


class IncidentStatusHistoryTests(AdminTestBase):

    def test_bulk_action_records_each_change(self):
        self.run_action("mark_resolved", self.a, self.b)
        entries = StatusHistory.objects.order_by("incident_id")
        self.assertEqual(
            [(e.incident, e.from_status, e.to_status, e.changed_by) for e in entries],
            [
                (self.a, Incident.Status.UNCONFIRMED, Incident.Status.RESOLVED, self.admin_user),
                (self.b, Incident.Status.CONFIRMED, Incident.Status.RESOLVED, self.admin_user),
            ],
        )

    def test_bulk_action_skips_history_for_unchanged_incidents(self):
        self.run_action("mark_confirmed", self.b)
        self.assertFalse(StatusHistory.objects.exists())

    def test_editing_status_on_the_form_records_the_change(self):
        url = f"{INCIDENT_URL}{self.a.id}/change/"
        data = {**self.change_form_data(url), "status": Incident.Status.CONFIRMED}
        self.assertEqual(self.client.post(url, data).status_code, 302)
        entry = StatusHistory.objects.get()
        self.assertEqual(
            (entry.incident, entry.from_status, entry.to_status, entry.changed_by),
            (self.a, Incident.Status.UNCONFIRMED, Incident.Status.CONFIRMED, self.admin_user),
        )

    def test_saving_without_a_status_change_records_nothing(self):
        url = f"{INCIDENT_URL}{self.a.id}/change/"
        data = {**self.change_form_data(url), "place_name": "Notun Bazar U-loop"}
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertFalse(StatusHistory.objects.exists())


class IncidentInlineTests(AdminTestBase):

    def setUp(self):
        super().setUp()
        self.history = StatusHistory.objects.create(incident=self.b, to_status=Incident.Status.UNCONFIRMED)
        self.repair = RepairRecord.objects.create(incident=self.b, note="Added to DNCC patching list.")
        self.url = f"{INCIDENT_URL}{self.b.id}/change/"

    def inline(self, prefix):
        response = self.client.get(self.url)
        return next(i for i in response.context["inline_admin_formsets"] if i.formset.prefix == prefix)

    def test_change_page_lists_history_and_repairs(self):
        self.assertEqual([f.instance for f in self.inline("status_history").formset.forms], [self.history])
        self.assertEqual([f.instance for f in self.inline("repairs").formset.forms], [self.repair])

    def test_history_inline_is_read_only(self):
        inline = self.inline("status_history")
        self.assertFalse(inline.has_add_permission)
        self.assertFalse(inline.formset.can_delete)
        # Only the hidden keys remain; nothing is editable
        self.assertEqual(set(inline.formset.forms[0].fields), {"id", "incident"})

    def test_adding_a_repair_records_who_logged_it(self):
        data = self.change_form_data(self.url)
        data.update({
            "repairs-TOTAL_FORMS": "2",
            "repairs-1-stage": RepairRecord.Stage.IN_PROGRESS,
            "repairs-1-note": "DNCC crew on site with bitumen.",
        })
        self.assertEqual(self.client.post(self.url, data).status_code, 302)
        added = self.b.repairs.get(stage=RepairRecord.Stage.IN_PROGRESS)
        self.assertEqual(added.created_by, self.admin_user)
        self.repair.refresh_from_db()
        self.assertIsNone(self.repair.created_by)


class StatusHistoryAdminTests(AdminTestBase):

    def setUp(self):
        super().setUp()
        self.entry = StatusHistory.objects.create(
            incident=self.b,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.admin_user,
        )

    def test_changelist_links_to_the_incident(self):
        response = self.client.get(HISTORY_URL)
        self.assertContains(response, f"{INCIDENT_URL}{self.b.id}/change/")

    def test_filter_by_new_status(self):
        self.assertEqual(self.changelist_ids(HISTORY_URL, "to_status__exact=confirmed"), {self.entry.id})
        self.assertEqual(self.changelist_ids(HISTORY_URL, "to_status__exact=resolved"), set())

    def test_history_cannot_be_added_or_edited(self):
        self.assertEqual(self.client.get(f"{HISTORY_URL}add/").status_code, 403)
        change_url = f"{HISTORY_URL}{self.entry.id}/change/"
        self.assertEqual(self.client.post(change_url, {"note": "edited"}).status_code, 403)


class RepairRecordAdminTests(AdminTestBase):

    def test_filter_by_stage(self):
        done = RepairRecord.objects.create(incident=self.b, stage=RepairRecord.Stage.DONE)
        RepairRecord.objects.create(incident=self.c)
        self.assertEqual(self.changelist_ids(REPAIR_URL, "stage__exact=done"), {done.id})

    def test_adding_a_repair_records_who_logged_it(self):
        response = self.client.post(f"{REPAIR_URL}add/", {
            "incident": self.c.id,
            "stage": RepairRecord.Stage.PLANNED,
            "note": "WASA notified about the missing cover.",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(RepairRecord.objects.get().created_by, self.admin_user)
