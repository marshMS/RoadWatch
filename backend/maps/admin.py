from math import cos, radians

from django.contrib import admin, messages
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from maps.admin_views import status_of
from maps.models import Incident, ResolveAttempt

# The incident page's small map also shows other reports this close, which may be the same problem
NEARBY_METRES = 300
METRES_PER_DEGREE = 111_320  # one degree of latitude is about 111 km


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "user", "resolved", "latitude", "longitude")
    list_display_links = ("id", "title")
    list_filter = ("category", "resolved")
    search_fields = ("title", "description", "user__email", "user__full_name")
    # load each incident's user together with it, instead of one query per row
    list_select_related = ("user",)

    # What the reporter sent stays as they sent it: who reported, the photo, the place and
    # the category the AI checked. An admin can only tidy the text and mark it resolved or open.
    fields = ("title", "description", "resolved", "category", "user", "photo_preview", "latitude", "longitude")
    readonly_fields = ("category", "user", "photo_preview", "latitude", "longitude")

    @admin.display(description="Photo")
    def photo_preview(self, incident):
        if not incident.photo:
            return "No photo"
        return format_html('<img src="{}" alt="" style="max-width: 320px">', incident.photo.url)

    # Incidents come from the app, where the AI checks the photo, so they can't be added here
    def has_add_permission(self, request):
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        # Adds the small map under the form (see templates/admin/maps/incident/change_form.html)
        incident = self.get_object(request, object_id)
        if incident is not None:
            extra_context = {**(extra_context or {}), "map_points": nearby_points(incident)}
        return super().change_view(request, object_id, form_url, extra_context)


def nearby_points(incident):
    """This incident and the reports within NEARBY_METRES of it, for the incident page's map"""
    lat_span = NEARBY_METRES / METRES_PER_DEGREE
    lng_span = lat_span / cos(radians(incident.latitude))  # degrees of longitude get shorter away from the equator
    nearby = Incident.objects.exclude(pk=incident.pk).filter(
        latitude__range=(incident.latitude - lat_span, incident.latitude + lat_span),
        longitude__range=(incident.longitude - lng_span, incident.longitude + lng_span),
    )[:50]

    def point(item):
        return {
            "lat": item.latitude,
            "lng": item.longitude,
            "title": item.title,
            "category": item.category,
            "status": status_of(item),
            "status_label": "Resolved" if item.resolved else "Open",
            "url": reverse("admin:maps_incident_change", args=[item.pk]),
        }

    return {"incident": point(incident), "nearby": [point(item) for item in nearby], "radius": NEARBY_METRES}


@admin.register(ResolveAttempt)
class ResolveAttemptAdmin(admin.ModelAdmin):
    """Every photo sent to resolve an incident and what the AI answered.

    The AI can be wrong, so an admin can overrule it in two ways:
    - on one attempt's page: choose an "Admin decision" and press Save
    - on the list: tick attempts and use the "Accept" or "Reject" action
    Accepting marks the incident resolved; rejecting reopens it.
    """

    list_description = (
        "Photos sent from the app to say a problem is fixed, and the AI's answer. "
        "If the AI got it wrong, open the attempt and set the admin decision."
    )
    list_display = ("created_at", "incident", "user", "status", "admin_decision", "incident_resolved")
    list_filter = ("status", "admin_decision", "incident__resolved", "created_at")
    search_fields = ("incident__title", "user__email", "reason")
    list_select_related = ("incident", "user", "reviewed_by")
    fields = (
        "incident", "user", "created_at", "photos",
        "status", "reason",
        "admin_decision", "reviewed_by", "reviewed_at",
    )
    # Only the admin decision can be changed; the rest is what the app sent and what the AI said
    readonly_fields = ("incident", "user", "created_at", "photos", "status", "reason", "reviewed_by", "reviewed_at")
    actions = ["accept_attempts", "reject_attempts"]

    @admin.display(description="Report photo / new photo")
    def photos(self, attempt):
        before = attempt.incident.photo.url if attempt.incident.photo else ""
        return format_html(
            '<img src="{}" alt="" style="max-width: 320px"> <img src="{}" alt="" style="max-width: 320px">',
            before, attempt.photo.url,
        )

    @admin.display(description="Incident resolved now", boolean=True, ordering="incident__resolved")
    def incident_resolved(self, attempt):
        return attempt.incident.resolved

    # ---------- The admin's decision ----------

    def save_model(self, request, obj, form, change):
        """Runs when Save is pressed on an attempt's page."""
        if "admin_decision" in form.changed_data and obj.admin_decision:
            apply_decision(request, obj)
        else:
            super().save_model(request, obj, form, change)

    @admin.action(description="Accept: mark the incident resolved")
    def accept_attempts(self, request, queryset):
        for attempt in queryset.select_related("incident"):
            attempt.admin_decision = ResolveAttempt.Decision.ACCEPTED
            apply_decision(request, attempt)
        self.message_user(request, f"{queryset.count()} incident(s) marked as resolved.", messages.SUCCESS)

    @admin.action(description="Reject: reopen the incident")
    def reject_attempts(self, request, queryset):
        for attempt in queryset.select_related("incident"):
            attempt.admin_decision = ResolveAttempt.Decision.REJECTED
            apply_decision(request, attempt)
        self.message_user(request, f"{queryset.count()} incident(s) reopened.", messages.SUCCESS)

    # Attempts are made by the app, so they can't be added here
    def has_add_permission(self, request):
        return False


def apply_decision(request, attempt):
    """Saves the admin's decision on the attempt, then resolves or reopens its incident to match."""
    with transaction.atomic():
        attempt.reviewed_by = request.user
        attempt.reviewed_at = timezone.now()
        attempt.save()

        # Accepted: the problem is fixed. Rejected: it is still there, so the incident is open again.
        attempt.incident.resolved = attempt.admin_decision == ResolveAttempt.Decision.ACCEPTED
        attempt.incident.save(update_fields=["resolved"])
