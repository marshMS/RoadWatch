from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from core.models import Category, Incident, RepairRecord, StatusHistory


class IncidentHistoryTestBase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.moderator = get_user_model().objects.create_user(
            email="nusrat@example.com", full_name="Nusrat Jahan", password="test-pass-123", is_staff=True
        )
        now = timezone.now()
        cls.incident = Incident.objects.create(
            category=Category.objects.create(slug="road_digging", name="Road Digging"),
            severity=Incident.Severity.HIGH,
            status=Incident.Status.CONFIRMED,
            place_name="Rokeya Sarani, Kazipara",
            latitude=23.7972,
            longitude=90.3735,
            first_seen=now - timedelta(days=2),
            last_seen=now,
        )


class StatusHistoryTests(IncidentHistoryTestBase):

    def test_entries_are_listed_oldest_first(self):
        now = timezone.now()
        later = StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
            changed_by=self.moderator,
            created_at=now,
        )
        first = StatusHistory.objects.create(
            incident=self.incident, to_status=Incident.Status.UNCONFIRMED, created_at=now - timedelta(hours=5)
        )
        self.assertEqual(list(self.incident.status_history.all()), [first, later])

    def test_first_entry_has_no_previous_status(self):
        entry = StatusHistory.objects.create(incident=self.incident, to_status=Incident.Status.UNCONFIRMED)
        self.assertEqual(entry.from_status, "")
        self.assertIsNone(entry.changed_by)

    def test_str_describes_the_change(self):
        entry = StatusHistory.objects.create(
            incident=self.incident,
            from_status=Incident.Status.UNCONFIRMED,
            to_status=Incident.Status.CONFIRMED,
        )
        self.assertEqual(str(entry), "Unconfirmed → Confirmed")

    def test_history_is_deleted_with_its_incident(self):
        StatusHistory.objects.create(incident=self.incident, to_status=Incident.Status.UNCONFIRMED)
        self.incident.delete()
        self.assertFalse(StatusHistory.objects.exists())

    def test_history_survives_moderator_account_deletion(self):
        entry = StatusHistory.objects.create(
            incident=self.incident, to_status=Incident.Status.CONFIRMED, changed_by=self.moderator
        )
        self.moderator.delete()
        entry.refresh_from_db()
        self.assertIsNone(entry.changed_by)


class RepairRecordTests(IncidentHistoryTestBase):

    def test_new_record_is_planned(self):
        record = RepairRecord.objects.create(incident=self.incident, created_by=self.moderator)
        self.assertEqual(record.stage, RepairRecord.Stage.PLANNED)
        self.assertFalse(record.after_photo)

    def test_records_are_listed_oldest_first(self):
        now = timezone.now()
        done = RepairRecord.objects.create(incident=self.incident, stage=RepairRecord.Stage.DONE, created_at=now)
        planned = RepairRecord.objects.create(incident=self.incident, created_at=now - timedelta(days=1))
        self.assertEqual(list(self.incident.repairs.all()), [planned, done])

    def test_str_shows_stage(self):
        record = RepairRecord.objects.create(incident=self.incident, stage=RepairRecord.Stage.IN_PROGRESS)
        self.assertEqual(str(record), "In progress")

    def test_records_are_deleted_with_their_incident(self):
        RepairRecord.objects.create(incident=self.incident)
        self.incident.delete()
        self.assertFalse(RepairRecord.objects.exists())
