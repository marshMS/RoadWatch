from django.db import transaction

from moderation.models import Review, StatusHistory


@transaction.atomic
def set_status(incidents, status, changed_by, note=""):
    """Move incidents to `status`, writing each real change to the history; returns how many changed."""
    reviews = list(
        Review.objects.select_for_update()
        .filter(incident__in=incidents)
        .exclude(status=status)
        .values_list("pk", "status")
    )
    StatusHistory.objects.bulk_create(
        StatusHistory(incident_id=pk, from_status=old, to_status=status, changed_by=changed_by, note=note)
        for pk, old in reviews
    )
    return Review.objects.filter(pk__in=[pk for pk, _ in reviews]).update(status=status)
