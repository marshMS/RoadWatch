from urllib.parse import urlencode

from django.contrib import admin
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils import timezone

from maps.models import Incident
from moderation import dashboard
from moderation.models import AIAnalysis, Status

INCIDENTS = "admin:maps_incident_changelist"
UNCONFIRMED = {"review__status__exact": Status.UNCONFIRMED}


def _url(name, **query):
    url = reverse(name)
    return f"{url}?{urlencode(query)}" if query else url


def dashboard_context(now=None):
    """Tiles that each open the list they count, plus the two tables under them."""
    now = now or timezone.now()
    counts = dashboard.overview_counts(now)
    today = str(dashboard.start_of(now))

    tiles = [
        ("Reports to review", counts["unconfirmed"], _url(INCIDENTS, **UNCONFIRMED)),
        ("Waiting since before today", counts["waiting_before_today"], _url(
            INCIDENTS, **UNCONFIRMED, review__received_at__lt=today
        )),
        ("AI disagrees with the reporter", counts["ai_disagrees"], _url(INCIDENTS, **UNCONFIRMED, ai="disagrees")),
        ("Received today", counts["received_today"], _url(INCIDENTS, review__received_at__gte=today)),
        ("Confirmed, not fixed yet", counts["confirmed"], _url(INCIDENTS, review__status__exact=Status.CONFIRMED)),
        ("Fixed in the last 7 days", counts["resolved_this_week"], _url(
            "admin:moderation_statushistory_changelist",
            to_status__exact=Status.RESOLVED,
            created_at__gte=str(dashboard.week_ago(now)),
        )),
        ("Incidents on the map", counts["incidents"], _url("moderation_map")),
    ]
    return {
        "tiles": [{"label": label, "value": value, "url": url} for label, value, url in tiles],
        "oldest_unconfirmed": [
            {"incident": incident, "ai_check": ai_check(incident)} for incident in dashboard.oldest_unconfirmed()
        ],
        "recent_changes": dashboard.recent_changes(),
    }


def ai_check(incident):
    """The AI's verdict in a few words, and whether it disagrees with the reporter."""
    analysis = getattr(incident, "ai_analysis", None)
    if analysis is None:
        return {"text": "Not checked", "disagrees": False}
    if analysis.status != AIAnalysis.Status.DONE:
        return {"text": analysis.get_status_display(), "disagrees": False}
    if analysis.suggested_category == incident.category:
        return {"text": "Agrees", "disagrees": False}
    return {"text": f"Suggests {analysis.get_suggested_category_display()}", "disagrees": True}


def moderation_map(request):
    """Every incident on an OpenStreetMap map, for administrators."""
    context = {
        **admin.site.each_context(request),
        "title": "Live map",
        "statuses": Status.choices,
        "categories": Incident.Category.choices,
    }
    return TemplateResponse(request, "admin/moderation_map.html", context)
