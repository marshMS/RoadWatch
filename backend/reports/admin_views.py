from urllib.parse import urlencode

from django.contrib import admin
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils import timezone

from core.models import Category, Incident
from reports import dashboard
from reports.models import AIAnalysis, Report

PENDING = {"review_status__exact": Report.ReviewStatus.PENDING}


def _url(name, **query):
    url = reverse(name)
    return f"{url}?{urlencode(query)}" if query else url


def dashboard_context(now=None):
    """Tiles that each open the list they count, plus the two tables under them."""
    now = now or timezone.now()
    counts = dashboard.overview_counts(now)
    today = str(dashboard.start_of(now))
    reports, incidents = "admin:reports_report_changelist", "admin:core_incident_changelist"

    tiles = [
        ("Reports to review", counts["pending"], _url(reports, **PENDING)),
        ("Waiting since before today", counts["pending_before_today"], _url(reports, **PENDING, created_at__lt=today)),
        ("AI disagrees with the reporter", counts["ai_disagrees"], _url(reports, **PENDING, ai="disagrees")),
        ("Reports today", counts["reports_today"], _url(reports, created_at__gte=today)),
        ("Incidents to confirm", counts["unconfirmed"], _url(incidents, status__exact=Incident.Status.UNCONFIRMED)),
        ("Confirmed, not fixed yet", counts["confirmed"], _url(incidents, status__exact=Incident.Status.CONFIRMED)),
        ("Fixed in the last 7 days", counts["resolved_this_week"], _url(
            "admin:core_statushistory_changelist",
            to_status__exact=Incident.Status.RESOLVED,
            created_at__gte=str(dashboard.week_ago(now)),
        )),
        ("Incidents on the map", counts["incidents"], _url("moderation_map")),
    ]
    return {
        "tiles": [{"label": label, "value": value, "url": url} for label, value, url in tiles],
        "oldest_pending": [
            {"report": report, "ai_check": ai_check(report)} for report in dashboard.oldest_pending()
        ],
        "recent_changes": dashboard.recent_changes(),
    }


def ai_check(report):
    """The AI's verdict in a few words, and whether it disagrees with the reporter."""
    analysis = getattr(report, "ai_analysis", None)
    if analysis is None:
        return {"text": "Not checked", "disagrees": False}
    if analysis.status != AIAnalysis.Status.DONE:
        return {"text": analysis.get_status_display(), "disagrees": False}
    if analysis.suggested_category_id == report.category_id:
        return {"text": "Agrees", "disagrees": False}
    return {"text": f"Suggests {analysis.suggested_category}", "disagrees": True}


def moderation_map(request):
    """Every incident and report on an OpenStreetMap map, for administrators."""
    context = {
        **admin.site.each_context(request),
        "title": "Live map",
        "statuses": Incident.Status.choices,
        "categories": Category.objects.order_by("name"),
    }
    return TemplateResponse(request, "admin/moderation_map.html", context)
