from datetime import timedelta

from django.utils import timezone

from maps.models import Incident
from moderation.models import RepairRecord, Review, Status, StatusHistory
from moderation.tests.base import ModerationTestCase, make_incident


class ReviewTests(ModerationTestCase):

    def test_new_incidents_wait_for_review(self):
        incident = Incident.objects.create(
            title="Blocked road", description="Truck", category="blocked_road", latitude=23.7, longitude=90.4
        )
        review = Review.objects.get(incident=incident)
        self.assertEqual(review.status, Status.UNCONFIRMED)
        self.assertIsNone(review.severity)
        self.assertLess(timezone.now() - review.received_at, timedelta(seconds=5))

    def test_saving_again_does_not_queue_twice(self):
        self.old.title = "Big pothole at Farmgate"
        self.old.save()
        self.assertEqual(Review.objects.filter(incident=self.old).count(), 1)

    def test_review_goes_with_its_incident(self):
        self.old.delete()
        self.assertFalse(Review.objects.filter(pk=self.old.pk).exists())

    def test_str_is_the_status(self):
        self.assertEqual(str(self.checked.review), "Confirmed")


class StatusHistoryTests(ModerationTestCase):

    def record(self, to_status, minutes_ago, **fields):
        return StatusHistory.objects.create(
            incident=self.old, from_status=Status.UNCONFIRMED, to_status=to_status,
            created_at=timezone.now() - timedelta(minutes=minutes_ago), **fields,
        )

    def test_entries_are_listed_oldest_first(self):
        later = self.record(Status.RESOLVED, 5)
        earlier = self.record(Status.CONFIRMED, 50)
        self.assertEqual(list(self.old.status_history.all()), [earlier, later])

    def test_str_describes_the_change(self):
        self.assertEqual(str(self.record(Status.REJECTED, 1)), "Unconfirmed → Rejected")

    def test_history_survives_moderator_account_deletion(self):
        entry = self.record(Status.CONFIRMED, 1, changed_by=self.moderator)
        self.moderator.delete()
        entry.refresh_from_db()
        self.assertIsNone(entry.changed_by)

    def test_history_goes_with_its_incident(self):
        self.record(Status.CONFIRMED, 1)
        self.old.delete()
        self.assertFalse(StatusHistory.objects.exists())


class RepairRecordTests(ModerationTestCase):

    def test_new_record_is_planned(self):
        record = RepairRecord.objects.create(incident=self.checked)
        self.assertEqual(record.stage, RepairRecord.Stage.PLANNED)
        self.assertEqual(str(record), "Planned")

    def test_records_are_listed_oldest_first(self):
        now = timezone.now()
        done = RepairRecord.objects.create(incident=self.checked, stage="done", created_at=now)
        planned = RepairRecord.objects.create(incident=self.checked, created_at=now - timedelta(days=1))
        self.assertEqual(list(self.checked.repairs.all()), [planned, done])


class HelperTests(ModerationTestCase):

    def test_make_incident_sets_the_review(self):
        incident = make_incident(status=Status.RESOLVED, severity=2)
        self.assertEqual((incident.review.status, incident.review.severity), (Status.RESOLVED, 2))
