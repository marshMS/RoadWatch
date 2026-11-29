from core.models import Incident
from moderation.models import Status, StatusHistory
from moderation.services import set_status
from moderation.tests.base import ModerationTestCase


class SetStatusTests(ModerationTestCase):

    def test_moves_incidents_and_records_who_and_why(self):
        changed = set_status(Incident.objects.filter(pk=self.old.pk), Status.REJECTED, self.moderator, "Too dark.")
        self.assertEqual(changed, 1)
        self.assertEqual(self.status_of(self.old), Status.REJECTED)
        entry = StatusHistory.objects.get()
        self.assertEqual(
            (entry.incident, entry.from_status, entry.to_status, entry.changed_by, entry.note),
            (self.old, Status.UNCONFIRMED, Status.REJECTED, self.moderator, "Too dark."),
        )

    def test_incidents_already_in_that_status_are_left_alone(self):
        changed = set_status(Incident.objects.all(), Status.CONFIRMED, self.moderator)
        self.assertEqual(changed, 2)
        self.assertEqual(
            set(StatusHistory.objects.values_list("incident", flat=True)), {self.old.pk, self.new.pk}
        )

    def test_unselected_incidents_are_untouched(self):
        set_status(Incident.objects.filter(pk=self.old.pk), Status.CONFIRMED, self.moderator)
        self.assertEqual(self.status_of(self.new), Status.UNCONFIRMED)

    def test_system_changes_have_no_moderator(self):
        set_status(Incident.objects.filter(pk=self.checked.pk), Status.EXPIRED, None)
        self.assertIsNone(StatusHistory.objects.get().changed_by)
