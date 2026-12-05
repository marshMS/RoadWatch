from django.contrib import admin
from django.contrib.auth import get_user_model
from django.urls import reverse

from community.models import Message
from maps.models import ResolveAttempt
from moderation.models import AIAnalysis, RepairRecord, StatusHistory
from moderation.tests.base import PASSWORD, ModerationTestCase, make_user
from places.models import Area

ADMIN_URL = "/admin/"
USER_URL = "/admin/users/user/"


class AdminAccessTests(ModerationTestCase):

    def test_anonymous_user_is_sent_to_login(self):
        self.client.logout()
        response = self.client.get(ADMIN_URL)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_staff_who_are_not_administrators_are_refused(self):
        self.client.force_login(make_user("helper@example.com", "Helper", is_staff=True))
        for url in (ADMIN_URL, "/admin/maps/incident/", "/admin/map/"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn("/admin/login/", response["Location"])

    def test_staff_who_are_not_administrators_cannot_sign_in(self):
        make_user("helper@example.com", "Helper", is_staff=True)
        self.client.logout()
        response = self.client.post(
            "/admin/login/", {"username": "helper@example.com", "password": PASSWORD, "next": ADMIN_URL}
        )
        self.assertContains(response, "Only administrators can sign in here.")

    def test_administrators_sign_in_with_their_email(self):
        self.client.logout()
        self.assertContains(self.client.get("/admin/login/"), "Email address")
        response = self.client.post(
            "/admin/login/", {"username": "nusrat@example.com", "password": PASSWORD, "next": ADMIN_URL}
        )
        self.assertRedirects(response, ADMIN_URL, fetch_redirect_response=False)

    def test_home_address_redirects_to_the_admin(self):
        self.client.logout()
        self.assertRedirects(self.client.get("/"), ADMIN_URL, fetch_redirect_response=False)


class SiteTests(ModerationTestCase):

    def test_site_is_branded_and_themed(self):
        response = self.client.get(ADMIN_URL)
        self.assertContains(response, "RoadWatch Dhaka moderation")
        self.assertContains(response, "roadwatch/admin.css")

    def test_login_page_uses_the_theme_too(self):
        self.client.logout()
        self.assertContains(self.client.get("/admin/login/"), "roadwatch/admin.css")

    def test_groups_are_hidden(self):
        self.assertNotContains(self.client.get(ADMIN_URL), "/admin/auth/group/")
        self.assertEqual(self.client.get("/admin/auth/group/").status_code, 404)


class EveryAdminPageTests(ModerationTestCase):
    """Each registered model's list, add and change pages open for an administrator."""

    def setUp(self):
        super().setUp()
        StatusHistory.objects.create(incident=self.old, from_status="unconfirmed", to_status="confirmed")
        RepairRecord.objects.create(incident=self.checked, created_by=self.moderator)
        AIAnalysis.objects.create(incident=self.old)
        # one row per registered model, so its change page has something to open
        Area.objects.create(name="Test Area", min_lat=23.70, max_lat=23.80, min_lng=90.40, max_lng=90.50)
        Message.objects.create(room="mirpur", user=self.moderator, text="Road 10 is clear")
        ResolveAttempt.objects.create(
            incident=self.old, user=self.moderator, photo="resolve_attempts/after.jpg",
            status=ResolveAttempt.Status.NOT_RESOLVED, reason="The pothole is still there.",
        )

    def test_list_add_and_change_pages_open(self):
        request = self.client.get(ADMIN_URL).wsgi_request
        for model, model_admin in admin.site._registry.items():
            prefix = f"admin:{model._meta.app_label}_{model._meta.model_name}"
            with self.subTest(model=model._meta.label):
                self.assertEqual(self.client.get(reverse(f"{prefix}_changelist")).status_code, 200)
                obj = model._default_manager.first()
                self.assertEqual(self.client.get(reverse(f"{prefix}_change", args=[obj.pk])).status_code, 200)
                if model_admin.has_add_permission(request):
                    self.assertEqual(self.client.get(reverse(f"{prefix}_add")).status_code, 200)

    def test_list_searches_run(self):
        for model, model_admin in admin.site._registry.items():
            if model_admin.search_fields:
                url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist")
                with self.subTest(model=model._meta.label):
                    self.assertEqual(self.client.get(url, {"q": "sadia"}).status_code, 200)


class UserAdminTests(ModerationTestCase):

    def test_search_by_name(self):
        response = self.client.get(USER_URL, {"q": "Sadia"})
        self.assertEqual(list(response.context["cl"].result_list), [self.citizen])

    def test_add_a_user(self):
        response = self.client.post(f"{USER_URL}add/", {
            "email": "rafi@example.com",
            "full_name": "Rafi Ahmed",
            "phone": "01711000000",
            "password1": "a-long-pass-4321",
            "password2": "a-long-pass-4321",
        })
        user = get_user_model().objects.get(email="rafi@example.com")
        self.assertRedirects(response, f"{USER_URL}{user.pk}/change/", fetch_redirect_response=False)
        self.assertTrue(user.check_password("a-long-pass-4321"))

    def test_make_a_user_an_administrator(self):
        response = self.client.post(f"{USER_URL}{self.citizen.pk}/change/", {
            "email": "sadia@example.com",
            "full_name": "Sadia Islam",
            "phone": "",
            "is_active": "on",
            "is_staff": "on",
            "is_superuser": "on",
            "last_login_0": "", "last_login_1": "",
            "date_joined_0": "2026-11-01", "date_joined_1": "10:00:00",
        })
        self.assertRedirects(response, USER_URL, fetch_redirect_response=False)
        self.citizen.refresh_from_db()
        self.assertTrue(self.citizen.is_superuser)