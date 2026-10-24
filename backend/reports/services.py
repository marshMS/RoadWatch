from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from core.models import Incident
from reports.models import Report


@transaction.atomic
def review_reports(reports, status, moderator, note=""):
    """Record a moderator's decision on the pending reports; returns how many changed."""
    pending = reports.filter(review_status=Report.ReviewStatus.PENDING)
    incident_ids = set(pending.exclude(incident=None).values_list("incident_id", flat=True))

    changed = pending.update(
        review_status=status,
        reviewed_by=moderator,
        reviewed_at=timezone.now(),
        moderator_note=note,
    )
    if status == Report.ReviewStatus.REJECTED:
        _refresh_report_counts(incident_ids)
    return changed


def _refresh_report_counts(incident_ids):
    # Rejected reports no longer count as evidence for their incident
    incidents = list(Incident.objects.filter(pk__in=incident_ids).annotate(
        valid_reports=Count("reports", filter=~Q(reports__review_status=Report.ReviewStatus.REJECTED))
    ))
    for incident in incidents:
        incident.report_count = incident.valid_reports
    Incident.objects.bulk_update(incidents, ["report_count"])
