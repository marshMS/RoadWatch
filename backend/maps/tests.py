import shutil
import tempfile
from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from maps.models import Incident, ResolveAttempt
from maps.management.commands.seed_map_demo import PHOTOS_FOLDER
from moderation.models import AIAnalysis, Review, Status
from users.models import User

URL = "/api/incidents/"

# Test photos are saved here and deleted afterwards
TEST_MEDIA = tempfile.mkdtemp()


def make_photo():
    """A tiny real image, like the one the app uploads"""
    file = BytesIO()
    Image.new("RGB", (10, 10)).save(file, "JPEG")
    return SimpleUploadedFile("photo.jpg", file.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class IncidentTests(APITestCase):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA, ignore_errors=True)

    # Runs before every test: one user and one incident
    def setUp(self):
        # Mock AI so submission tests never call the external provider.
        # tests receive a simulated MATCH response instead of calling OpenRouter.
        self.ai_patcher = patch(
            "maps.views.verify_incident_category",
            return_value={
                "status": "MATCH",
                "reason": "The image matches the selected category.",
            },
        )
        self.mock_ai = self.ai_patcher.start()
        self.addCleanup(self.ai_patcher.stop)


        self.user = User.objects.create_user(
            email="user@example.com",
            password="S3cure-pass-123",
            full_name="Test User",
        )
        self.incident = Incident.objects.create(
            title="Deep pothole",
            description="Rickshaws have to go around it.",
            category="pothole",
            latitude=23.815,
            longitude=90.426,
        )
        self.incident_url = f"/api/incidents/{self.incident.id}/"

        # What the app sends to create an incident
        self.new_incident = {
            "title": "Flooded road",
            "description": "Knee-deep water.",
            "category": "waterlogging",
            "photo": make_photo(),
            "latitude": 23.780,
            "longitude": 90.400,
        }
    def login(self):
        self.client.force_authenticate(self.user)

    # ---------- Viewing: anyone can ----------

    def test_anyone_can_see_the_list(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Deep pothole")

    def test_anyone_can_see_one_incident(self):
        response = self.client.get(self.incident_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["title"], "Deep pothole")
        self.assertEqual(response.data["description"], "Rickshaws have to go around it.")
        self.assertEqual(response.data["category_name"], "Pothole")

    def test_incident_that_does_not_exist(self):
        response = self.client.get("/api/incidents/9999/")
        self.assertEqual(response.status_code, 404)

    # ---------- Filter by category ----------

    def test_filter_shows_only_that_category(self):
        Incident.objects.create(**self.new_incident)  # a waterlogging incident
        response = self.client.get(URL, {"category": "waterlogging"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Flooded road")

    def test_filter_with_no_matches_is_empty(self):
        response = self.client.get(URL, {"category": "road_digging"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_filter_with_wrong_category_is_rejected(self):
        response = self.client.get(URL, {"category": "volcano"})
        self.assertEqual(response.status_code, 400)

    # ---------- Logged out: no changes allowed ----------

    def test_logged_out_user_cannot_create(self):
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 401)

    def test_logged_out_user_cannot_edit(self):
        response = self.client.patch(self.incident_url, {"title": "Changed"})
        self.assertEqual(response.status_code, 401)

    def test_logged_out_user_cannot_delete(self):
        response = self.client.delete(self.incident_url)
        self.assertEqual(response.status_code, 401)

    # ---------- Logged in ----------

    def test_logged_in_user_can_create(self):
        self.login()
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["title"], "Flooded road")
        self.assertEqual(Incident.objects.count(), 2)

    def test_photo_is_saved_with_the_incident(self):
        self.login()
        response = self.client.post(URL, self.new_incident)
        detail = self.client.get(f"{URL}{response.data['id']}/")
        self.assertIn("/media/incidents/", detail.data["photo"])

    def test_new_incident_belongs_to_logged_in_user(self):
        self.login()
        response = self.client.post(URL, self.new_incident)
        incident = Incident.objects.get(id=response.data["id"])
        self.assertEqual(incident.user, self.user)

    def test_verified_submission_reaches_moderation_with_its_ai_result(self):
        self.login()
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 201)
        incident = Incident.objects.get(pk=response.data["id"])
        self.assertEqual(incident.review.status, Status.UNCONFIRMED)
        self.assertIsNone(incident.review.severity)
        self.assertEqual(incident.ai_analysis.status, AIAnalysis.Status.DONE)
        self.assertEqual(incident.ai_analysis.suggested_category, "waterlogging")
        self.assertEqual(incident.ai_analysis.raw_response, self.mock_ai.return_value)
        self.assertIsNotNone(incident.ai_analysis.completed_at)
        self.mock_ai.assert_called_once()
        self.assertEqual(self.mock_ai.call_args.args[1], "Waterlogging")

        administrator = User.objects.create_superuser(
            email="admin@example.com", password="Test-pass-123", full_name="Administrator",
        )
        self.client.force_authenticate(administrator)
        dashboard = self.client.get("/api/moderation/dashboard/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(dashboard.data["pending_reports"], 2)
        features = self.client.get("/api/moderation/map/").data["features"]
        point = next(feature for feature in features if feature["properties"]["id"] == incident.pk)
        self.assertEqual(point["properties"]["status"], "unconfirmed")

        self.client.force_login(administrator)
        self.assertContains(self.client.get("/admin/maps/incident/"), "Flooded road")
        self.assertContains(self.client.get("/admin/moderation/aianalysis/"), "Flooded road")
        self.assertContains(
            self.client.get(f"/admin/maps/incident/{incident.pk}/change/"),
            "The image matches the selected category.",
        )

    def test_mismatch_and_uncertain_do_not_create_moderation_records(self):
        self.login()
        before = (Incident.objects.count(), Review.objects.count(), AIAnalysis.objects.count())
        for verdict in ("MISMATCH", "UNCERTAIN"):
            with self.subTest(verdict=verdict):
                result = {"status": verdict, "reason": "The selected category is not clearly visible."}
                self.mock_ai.return_value = result
                self.new_incident["photo"] = make_photo()
                response = self.client.post(URL, self.new_incident)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data["verification"], result)
                self.assertEqual(
                    (Incident.objects.count(), Review.objects.count(), AIAnalysis.objects.count()), before,
                )

    def test_ai_failure_returns_503_without_saving_a_submission(self):
        self.login()
        self.mock_ai.side_effect = TimeoutError("Provider timed out")
        with self.assertLogs("maps.views", level="ERROR"):
            response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(Incident.objects.count(), 1)
        self.assertEqual(Review.objects.count(), 1)
        self.assertFalse(AIAnalysis.objects.exists())

    def test_analysis_save_failure_rolls_back_incident_and_review(self):
        self.login()
        with patch("maps.views.AIAnalysis.objects.create", side_effect=RuntimeError("Database failure")):
            with self.assertRaises(RuntimeError):
                self.client.post(URL, self.new_incident)
        self.assertEqual(Incident.objects.count(), 1)
        self.assertEqual(Review.objects.count(), 1)
        self.assertFalse(AIAnalysis.objects.exists())

    def test_incident_stays_when_its_user_is_deleted(self):
        self.login()
        response = self.client.post(URL, self.new_incident)
        self.user.delete()
        incident = Incident.objects.get(id=response.data["id"])
        self.assertIsNone(incident.user)

    def test_logged_in_user_can_edit(self):
        self.login()
        response = self.client.patch(self.incident_url, {"title": "Changed"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["title"], "Changed")

    def test_logged_in_user_can_delete(self):
        self.login()
        response = self.client.delete(self.incident_url)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Incident.objects.count(), 0)

    # ---------- Wrong data is rejected ----------

    def test_title_is_required(self):
        self.login()
        del self.new_incident["title"]
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 400)

    def test_photo_is_required(self):
        self.login()
        del self.new_incident["photo"]
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 400)
        self.assertIn("photo", response.data)

    def test_file_that_is_not_a_photo_is_rejected(self):
        self.login()
        self.new_incident["photo"] = SimpleUploadedFile("photo.jpg", b"not an image")
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 400)
        self.assertIn("photo", response.data)

    def test_wrong_category_is_rejected(self):
        self.login()
        self.new_incident["category"] = "volcano"
        response = self.client.post(URL, self.new_incident)
        self.assertEqual(response.status_code, 400)

    # ---------- Demo data command ----------

    @override_settings(DEBUG=True)
    def test_seed_command_creates_incidents_with_photos(self):
        call_command("seed_map_demo")
        self.assertEqual(Incident.objects.count(), 24)
        # every incident has a photo and the user who reported it
        self.assertFalse(Incident.objects.filter(photo="").exists())
        self.assertFalse(Incident.objects.filter(user=None).exists())

    def test_every_category_has_a_demo_photo(self):
        for category in Incident.Category.values:
            with self.subTest(category=category):
                self.assertTrue((PHOTOS_FOLDER / f"{category}.jpg").exists())

    @override_settings(DEBUG=True)
    def test_seed_command_creates_fazly_who_can_log_in(self):
        call_command("seed_map_demo")
        response = self.client.post("/api/auth/jwt/create/", {"email": "fazly@gmail.com", "password": "123"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Incident.objects.filter(user__email="fazly@gmail.com").count(), 6)

    @override_settings(DEBUG=True)
    def test_seed_command_can_run_twice(self):
        call_command("seed_map_demo")
        call_command("seed_map_demo")
        self.assertEqual(Incident.objects.count(), 24)
        self.assertEqual(User.objects.filter(email="fazly@gmail.com").count(), 1)


MY_REPORTS = "/api/my-reports/"


class MyReportTests(APITestCase):

    # Runs before every test: my report, and someone else's
    def setUp(self):
        self.me = User.objects.create_user(email="me@example.com", password="S3cure-pass-123", full_name="Me")
        self.other = User.objects.create_user(email="sadia@example.com", password="S3cure-pass-123", full_name="Sadia")

        self.mine = Incident.objects.create(
            user=self.me, title="Flooded road", description="Knee-deep water.",
            category="waterlogging", latitude=23.807, longitude=90.368,
        )
        self.not_mine = Incident.objects.create(
            user=self.other, title="Deep pothole", description="Near the bus stand.",
            category="pothole", latitude=23.746, longitude=90.374,
        )
        self.client.force_authenticate(self.me)

    def test_logged_out_user_is_refused(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(MY_REPORTS).status_code, 401)

    def test_shows_only_my_reports(self):
        response = self.client.get(MY_REPORTS)
        self.assertEqual(response.status_code, 200)
        self.assertEqual([report["title"] for report in response.data], ["Flooded road"])

    def test_newest_report_first(self):
        Incident.objects.create(
            user=self.me, title="Newest", description="d", category="pothole", latitude=23.8, longitude=90.4
        )
        response = self.client.get(MY_REPORTS)
        self.assertEqual(response.data[0]["title"], "Newest")

    def test_see_one_of_my_reports(self):
        response = self.client.get(f"{MY_REPORTS}{self.mine.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["title"], "Flooded road")
        self.assertEqual(response.data["category_name"], "Waterlogging")

    def test_cannot_see_someone_elses_report(self):
        response = self.client.get(f"{MY_REPORTS}{self.not_mine.id}/")
        self.assertEqual(response.status_code, 404)

    def test_can_delete_my_report(self):
        response = self.client.delete(f"{MY_REPORTS}{self.mine.id}/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Incident.objects.filter(id=self.mine.id).exists())

    def test_cannot_delete_someone_elses_report(self):
        response = self.client.delete(f"{MY_REPORTS}{self.not_mine.id}/")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Incident.objects.filter(id=self.not_mine.id).exists())

    def test_reports_cannot_be_sent_or_edited_here(self):
        self.assertEqual(self.client.post(MY_REPORTS, {"title": "x"}).status_code, 405)
        self.assertEqual(self.client.patch(f"{MY_REPORTS}{self.mine.id}/", {"title": "x"}).status_code, 405)


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class ResolveIncidentTests(APITestCase):
    """POST /api/incidents/<id>/resolve/ with a new photo; the AI decides if it is fixed"""

    def setUp(self):
        self.user = User.objects.create_user(email="fixer@example.com", password="S3cure-pass-123", full_name="Fixer")
        self.incident = Incident.objects.create(
            title="Deep pothole",
            description="Rickshaws have to go around it.",
            category="pothole",
            photo=make_photo(),
            latitude=23.815,
            longitude=90.426,
        )
        self.url = f"/api/incidents/{self.incident.id}/resolve/"

    def ai_answers(self, status):
        """Pretend the AI gave this answer, so the tests never call OpenRouter"""
        patcher = patch("maps.views.check_resolved", return_value={"status": status, "reason": "Test reason."})
        mock = patcher.start()
        self.addCleanup(patcher.stop)
        return mock

    def resolve(self):
        return self.client.post(self.url, {"photo": make_photo()}, format="multipart")

    def test_new_incidents_are_not_resolved(self):
        self.assertFalse(self.incident.resolved)

    def test_you_must_be_logged_in(self):
        mock_ai = self.ai_answers("RESOLVED")
        self.assertEqual(self.resolve().status_code, 401)
        mock_ai.assert_not_called()

    def test_fixed_photo_marks_the_incident_resolved(self):
        self.ai_answers("RESOLVED")
        self.client.force_authenticate(self.user)
        response = self.resolve()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["resolved"])
        self.incident.refresh_from_db()
        self.assertTrue(self.incident.resolved)

    def test_every_answer_is_saved_as_an_attempt(self):
        self.ai_answers("RESOLVED")
        self.client.force_authenticate(self.user)
        response = self.resolve()

        attempt = ResolveAttempt.objects.get()
        self.assertEqual(response.data["attempt_id"], attempt.id)
        self.assertEqual(attempt.incident, self.incident)
        self.assertEqual(attempt.user, self.user)
        self.assertEqual(attempt.status, "RESOLVED")
        self.assertEqual(attempt.reason, "Test reason.")
        self.assertTrue(attempt.photo.name.startswith("resolve_attempts/"))

    def test_other_answers_keep_it_open(self):
        self.client.force_authenticate(self.user)
        for status in ("NOT_RESOLVED", "DIFFERENT_PLACE", "UNCERTAIN"):
            with self.subTest(status=status):
                with patch("maps.views.check_resolved", return_value={"status": status, "reason": "Test reason."}):
                    response = self.resolve()
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data["verification"]["status"], status)
                self.assertFalse(response.data["resolved"])
                self.incident.refresh_from_db()
                self.assertFalse(self.incident.resolved)
        # each try is kept, even though none of them resolved it
        self.assertEqual(ResolveAttempt.objects.count(), 3)

    def test_a_photo_is_required(self):
        mock_ai = self.ai_answers("RESOLVED")
        self.client.force_authenticate(self.user)
        response = self.client.post(self.url, {}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("photo", response.data)
        mock_ai.assert_not_called()

    def test_already_resolved(self):
        mock_ai = self.ai_answers("RESOLVED")
        self.incident.resolved = True
        self.incident.save()
        self.client.force_authenticate(self.user)
        self.assertEqual(self.resolve().status_code, 400)
        mock_ai.assert_not_called()

    def test_incident_without_a_photo(self):
        self.ai_answers("RESOLVED")
        self.incident.photo = ""
        self.incident.save()
        self.client.force_authenticate(self.user)
        self.assertEqual(self.resolve().status_code, 400)

    def test_ai_failure_keeps_it_open(self):
        self.client.force_authenticate(self.user)
        with patch("maps.views.check_resolved", side_effect=RuntimeError("OpenRouter is down")):
            response = self.resolve()
        self.assertEqual(response.status_code, 503)
        self.incident.refresh_from_db()
        self.assertFalse(self.incident.resolved)
        self.assertFalse(ResolveAttempt.objects.exists())

    def test_detail_shows_resolved(self):
        response = self.client.get(f"/api/incidents/{self.incident.id}/")
        self.assertIs(response.data["resolved"], False)

    def test_ai_gets_both_photos_and_answer_is_checked(self):
        # Fake OpenRouter's reply, to test maps/ai/resolve.py itself
        from maps.ai.resolve import check_resolved

        reply = '```json\n{"status": "RESOLVED", "reason": "Same road, pothole filled."}\n```'
        with patch("maps.ai.openrouter.requests.post") as post:
            post.return_value.json.return_value = {"choices": [{"message": {"content": reply}}]}
            result = check_resolved(self.incident, make_photo())

        self.assertEqual(result, {"status": "RESOLVED", "reason": "Same road, pothole filled."})
        content = post.call_args.kwargs["json"]["messages"][0]["content"]
        photos = [part for part in content if part["type"] == "image_url"]
        self.assertEqual(len(photos), 2)  # the report's photo and the new one
        self.assertTrue(photos[0]["image_url"]["url"].startswith("data:image/jpeg;base64,"))

    def test_unknown_ai_answer_is_an_error(self):
        from maps.ai.resolve import check_resolved

        with patch("maps.ai.openrouter.requests.post") as post:
            post.return_value.json.return_value = {"choices": [{"message": {"content": '{"status": "MAYBE", "reason": "x"}'}}]}
            with self.assertRaises(ValueError):
                check_resolved(self.incident, make_photo())
