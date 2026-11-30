from django.core.management import call_command
from django.test import override_settings
from rest_framework.test import APITestCase

from community.models import Message
from users.models import User

URL = "/api/community/messages/"


class MessageTests(APITestCase):

    # Runs before every test: two users and one message in Mirpur
    def setUp(self):
        self.user = User.objects.create_user(email="me@example.com", password="S3cure-pass-123", full_name="Me")
        self.other = User.objects.create_user(email="sadia@example.com", password="S3cure-pass-123", full_name="Sadia")
        Message.objects.create(room="mirpur", user=self.other, text="Water is going down")

    def login(self):
        self.client.force_authenticate(self.user)

    def test_logged_out_user_cannot_read(self):
        response = self.client.get(URL, {"room": "mirpur"})
        self.assertEqual(response.status_code, 401)

    def test_logged_out_user_cannot_post(self):
        response = self.client.post(URL, {"room": "mirpur", "text": "Hi"})
        self.assertEqual(response.status_code, 401)

    def test_read_a_room(self):
        self.login()
        response = self.client.get(URL, {"room": "mirpur"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0], {"email": "sadia@example.com", "text": "Water is going down"})

    def test_other_rooms_are_not_shown(self):
        self.login()
        response = self.client.get(URL, {"room": "uttara"})
        self.assertEqual(response.data, [])

    def test_room_is_required(self):
        self.login()
        self.assertEqual(self.client.get(URL).status_code, 400)
        self.assertEqual(self.client.get(URL, {"room": "mars"}).status_code, 400)

    def test_post_a_message(self):
        self.login()
        response = self.client.post(URL, {"room": "mirpur", "text": "Road 10 is clear"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data, {"room": "mirpur", "text": "Road 10 is clear"})
        self.assertEqual(Message.objects.get(text="Road 10 is clear").user, self.user)

    def test_newest_message_first(self):
        self.login()
        self.client.post(URL, {"room": "mirpur", "text": "Newest"})
        response = self.client.get(URL, {"room": "mirpur"})
        self.assertEqual(response.data[0]["text"], "Newest")

    def test_wrong_room_is_rejected(self):
        self.login()
        response = self.client.post(URL, {"room": "mars", "text": "Hi"})
        self.assertEqual(response.status_code, 400)

    def test_empty_or_long_text_is_rejected(self):
        self.login()
        self.assertEqual(self.client.post(URL, {"room": "mirpur", "text": ""}).status_code, 400)
        self.assertEqual(self.client.post(URL, {"room": "mirpur", "text": "x" * 501}).status_code, 400)

    def test_messages_cannot_be_edited_or_deleted(self):
        self.login()
        message = Message.objects.get()
        self.assertEqual(self.client.delete(f"{URL}{message.id}/").status_code, 405)
        self.assertEqual(self.client.patch(f"{URL}{message.id}/", {"text": "Changed"}).status_code, 405)
        message.refresh_from_db()
        self.assertEqual(message.text, "Water is going down")

    def test_read_one_message(self):
        self.login()
        message = Message.objects.get()
        response = self.client.get(f"{URL}{message.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["text"], "Water is going down")

    # ---------- Demo data command ----------

    @override_settings(DEBUG=True)
    def test_seed_command_fills_every_room(self):
        call_command("seed_messages")
        self.assertEqual(Message.objects.count(), 12)
        for room in Message.Room.values:
            self.assertTrue(Message.objects.filter(room=room).exists())

    @override_settings(DEBUG=True)
    def test_seed_command_can_run_twice(self):
        call_command("seed_messages")
        call_command("seed_messages")
        self.assertEqual(Message.objects.count(), 12)
