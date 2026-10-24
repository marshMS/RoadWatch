from django.contrib.auth import get_user_model
from django.test import TestCase

ADMIN_URL = "/admin/"


class AdminTestBase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="moderator", email="moderator@example.com", password="test-pass-123"
        )

    def setUp(self):
        self.client.force_login(self.admin_user)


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
