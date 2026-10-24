from django import template
from django.db.models import Count, Q

from core.models import Incident, StatusHistory
from reports.models import AIAnalysis, Report

register = template.Library()


@register.simple_tag
def moderation_summary():
    """What needs a moderator's attention, for the admin dashboard."""
    pending = Report.objects.filter(review_status=Report.ReviewStatus.PENDING)
    incidents = Incident.objects.aggregate(
        unconfirmed=Count("pk", filter=Q(status=Incident.Status.UNCONFIRMED)),
        active=Count("pk", filter=Q(status=Incident.Status.CONFIRMED)),
    )
    return {
        "pending_reports": pending.count(),
        "unconfirmed_incidents": incidents["unconfirmed"],
        "active_incidents": incidents["active"],
        "failed_ai_checks": AIAnalysis.objects.filter(status=AIAnalysis.Status.FAILED).count(),
        "oldest_pending": pending.select_related("category", "incident").order_by("created_at")[:5],
        "recent_changes": StatusHistory.objects.select_related("incident", "changed_by").order_by("-created_at")[:6],
    }
