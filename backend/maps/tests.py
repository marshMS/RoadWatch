from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core.models import Category, Incident

# Must match the values the seed command uses
NSU_LAT = 23.815
NSU_LNG = 90.426
SPREAD = 0.02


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

    def test_all_incidents_are_near_nsu(self):
        self.run_seed()
        outside = (
            Incident.objects.filter(latitude__lt=NSU_LAT - SPREAD)
            | Incident.objects.filter(latitude__gt=NSU_LAT + SPREAD)
            | Incident.objects.filter(longitude__lt=NSU_LNG - SPREAD)
            | Incident.objects.filter(longitude__gt=NSU_LNG + SPREAD)
        )
        self.assertEqual(outside.count(), 0)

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