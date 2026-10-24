from django.contrib import admin
from django.template.response import TemplateResponse

from core.models import Category, Incident


def moderation_map(request):
    """Every incident and report on an OpenStreetMap map, for staff."""
    context = {
        **admin.site.each_context(request),
        "title": "Live map",
        "statuses": Incident.Status.choices,
        "categories": Category.objects.order_by("name"),
    }
    return TemplateResponse(request, "admin/moderation_map.html", context)
