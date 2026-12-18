"""The admin dashboard and the live map.

dashboard_context()  the numbers and tables on the admin home page
live_map()           the "Live map" page
live_map_data()      every open incident as GeoJSON, which the map page loads
"""

from urllib.parse import urlencode

from django.contrib import admin
from django.http import JsonResponse
from django.template.response import TemplateResponse
from django.urls import reverse

from community.models import Message
from maps.models import Incident, ResolveAttempt
from users.models import User


def admin_url(name, **filters):
    """The URL of an admin page, with list filters added, e.g. ?resolved__exact=0"""
    url = reverse(name)
    if filters:
        url += "?" + urlencode(filters)
    return url


def status_of(incident):
    """'open' or 'resolved': used for the map dot colour and the status pill"""
    return "resolved" if incident.resolved else "open"


# ---------- Dashboard (the admin home page) ----------

def dashboard_context():
    incidents = "admin:maps_incident_changelist"
    attempts = "admin:maps_resolveattempt_changelist"

    # Each tile shows a number and opens the list it counts
    tiles = [
        ("Open incidents", Incident.objects.filter(resolved=False).count(),
         admin_url(incidents, resolved__exact=0)),
        ("Resolved incidents", Incident.objects.filter(resolved=True).count(),
         admin_url(incidents, resolved__exact=1)),
        ("Resolve attempts to check", ResolveAttempt.objects.filter(admin_decision="").count(),
         admin_url(attempts, admin_decision__exact="")),
        ("Users", User.objects.count(), admin_url("admin:users_user_changelist")),
        ("Community messages", Message.objects.count(), admin_url("admin:community_message_changelist")),
        # The live map shows only open incidents, so count the same ones
        ("Incidents on the map", Incident.objects.filter(resolved=False).count(), admin_url("live_map")),
    ]

    return {
        "tiles": [{"label": label, "value": value, "url": url} for label, value, url in tiles],
        "latest_incidents": Incident.objects.select_related("user")[:8],  # newest first
        "latest_attempts": ResolveAttempt.objects.select_related("incident", "user")[:8],
    }


# ---------- Live map ----------

def live_map(request):
    context = {
        **admin.site.each_context(request),  # the sidebar and header
        "title": "Live map",
        "statuses": [("open", "Open")],  # resolved incidents are not on the live map
        "categories": Incident.Category.choices,
    }
    return TemplateResponse(request, "admin/live_map.html", context)


def live_map_data(request):
    """Every open incident as GeoJSON points for the map script.

    Resolved incidents get no marker; they stay in the Incidents list. If an admin rejects
    a resolve attempt, the incident is open again and its marker comes back.
    """
    features = []
    for incident in Incident.objects.filter(resolved=False):
        features.append({
            "type": "Feature",
            # GeoJSON puts longitude first
            "geometry": {"type": "Point", "coordinates": [incident.longitude, incident.latitude]},
            "properties": {
                "id": incident.pk,
                "title": incident.title,
                "category": incident.category,
                "category_name": incident.get_category_display(),
                "status": status_of(incident),
                "status_label": "Resolved" if incident.resolved else "Open",
                "photo": incident.photo.url if incident.photo else None,
                "admin_url": reverse("admin:maps_incident_change", args=[incident.pk]),
            },
        })
    return JsonResponse({"type": "FeatureCollection", "features": features})
