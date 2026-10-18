from django.test import TestCase
from django.urls import reverse

class IncidentAPITests(TestCase):
    def test_get_incidents_returns_empty_list(self):
        response = self.client.get('/api/incidents/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])


