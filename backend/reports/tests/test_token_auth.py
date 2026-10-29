from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.authtoken.models import Token

from reports.tests.test_admin import ReportAdminTestBase

LOGIN_URL = "/api/auth/login/"
LOGOUT_URL = "/api/auth/logout/"
DASHBOARD_URL = "/api/moderation/dashboard/"
MAP_URL = "/api/moderation/map/"
PASSWORD = "test-pass-123"


class LoginTests(ReportAdminTestBase):

    def setUp(self):
        super().setUp()
        cache.clear()  # the login throttle counts attempts in the cache

    def login(self, username="nusrat", password=PASSWORD):
        return self.client.post(LOGIN_URL, {"username": username, "password": password}, content_type="application/json")

    def test_administrator_gets_a_token(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["token"], Token.objects.get(user=self.moderator).key)
        self.assertEqual(body["user"], {"username": "nusrat", "is_superuser": True})

    def test_signing_in_again_returns_the_same_token(self):
        first = self.login().json()["token"]
        self.assertEqual(self.login().json()["token"], first)

    def test_wrong_password_is_refused(self):
        response = self.login(password="wrong")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "Wrong username or password."})
        self.assertFalse(Token.objects.exists())

    def test_unknown_user_gets_the_same_message(self):
        self.assertEqual(self.login(username="nobody").json(), {"detail": "Wrong username or password."})

    def test_citizens_cannot_sign_in(self):
        get_user_model().objects.create_user(username="rafi", password=PASSWORD)
        response = self.login(username="rafi")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {"detail": "Only administrators can sign in."})
        self.assertFalse(Token.objects.exists())

    def test_staff_who_are_not_administrators_cannot_sign_in(self):
        get_user_model().objects.create_user(username="helper", password=PASSWORD, is_staff=True)
        self.assertEqual(self.login(username="helper").status_code, 403)

    def test_inactive_administrators_cannot_sign_in(self):
        get_user_model().objects.filter(pk=self.moderator.pk).update(is_active=False)
        self.assertEqual(self.login().status_code, 400)

    def test_missing_fields_are_rejected(self):
        response = self.client.post(LOGIN_URL, {"username": "nusrat"}, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.json())

    def test_login_only_accepts_post(self):
        self.assertEqual(self.client.get(LOGIN_URL).status_code, 405)

    def test_repeated_attempts_are_throttled(self):
        codes = [self.login(password="wrong").status_code for _ in range(12)]
        self.assertEqual(codes[:10], [400] * 10)
        self.assertEqual(codes[10], 429)


class TokenAccessTests(ReportAdminTestBase):

    def get(self, url, token=None):
        self.client.logout()
        headers = {"HTTP_AUTHORIZATION": f"Token {token}"} if token else {}
        return self.client.get(url, **headers)

    def test_administrator_token_opens_both_moderation_endpoints(self):
        token = Token.objects.create(user=self.moderator).key
        self.assertEqual(self.get(DASHBOARD_URL, token).status_code, 200)
        self.assertEqual(self.get(MAP_URL, token).status_code, 200)

    def test_citizen_token_is_refused(self):
        token = Token.objects.create(user=self.citizen).key
        self.assertEqual(self.get(DASHBOARD_URL, token).status_code, 403)

    def test_made_up_token_is_unauthorised(self):
        self.assertEqual(self.get(DASHBOARD_URL, "not-a-real-token").status_code, 401)

    def test_no_token_is_asked_to_sign_in(self):
        self.assertEqual(self.get(DASHBOARD_URL).status_code, 401)

    def test_public_incident_list_needs_no_token(self):
        self.assertEqual(self.get("/api/incidents/").status_code, 200)


class LogoutTests(ReportAdminTestBase):

    def test_logout_deletes_the_token(self):
        token = Token.objects.create(user=self.moderator).key
        self.client.logout()
        response = self.client.post(LOGOUT_URL, HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Token.objects.exists())
        self.assertEqual(self.client.get(DASHBOARD_URL, HTTP_AUTHORIZATION=f"Token {token}").status_code, 401)

    def test_logout_needs_a_token(self):
        self.client.logout()
        self.assertEqual(self.client.post(LOGOUT_URL).status_code, 401)
