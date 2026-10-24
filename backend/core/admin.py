from django.contrib import admin, messages
from django.db import transaction
from django.db.models import Count
from django.utils.html import format_html
from django.utils.translation import ngettext

from core.models import Category, Incident, StatusHistory

admin.site.site_header = "RoadWatch Dhaka moderation"
admin.site.site_title = "RoadWatch Dhaka admin"
admin.site.index_title = "Moderation dashboard"

STATUS_COLOURS = {
    Incident.Status.UNCONFIRMED: "#b45309",
    Incident.Status.CONFIRMED: "#1d4ed8",
    Incident.Status.RESOLVED: "#15803d",
    Incident.Status.EXPIRED: "#6b7280",
}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "incident_count"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}
    ordering = ["name"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(incident_count=Count("incidents"))

    @admin.display(description="Incidents", ordering="incident_count")
    def incident_count(self, category):
        return category.incident_count


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = [
        "id", "place_name", "category", "severity", "status_badge", "report_count", "last_seen",
    ]
    list_display_links = ["id", "place_name"]
    list_filter = ["status", "category", "severity"]
    list_select_related = ["category"]
    search_fields = ["place_name", "category__name"]
    date_hierarchy = "last_seen"
    actions = ["mark_confirmed", "mark_resolved", "mark_expired"]

    # Activity fields are driven by incoming reports, not by moderators
    readonly_fields = ["report_count", "first_seen", "last_seen"]
    fieldsets = [
        (None, {"fields": ["category", "severity", "status", "place_name"]}),
        ("Location", {"fields": ["latitude", "longitude"]}),
        ("Activity", {"fields": ["report_count", "first_seen", "last_seen"]}),
    ]

    def has_add_permission(self, request):
        # Incidents are created by merging reports, never by hand
        return False

    def save_model(self, request, obj, form, change):
        if change and "status" in form.changed_data:
            StatusHistory.objects.create(
                incident=obj,
                from_status=form.initial["status"],
                to_status=obj.status,
                changed_by=request.user,
            )
        super().save_model(request, obj, form, change)

    @admin.display(description="Status", ordering="status")
    def status_badge(self, incident):
        return format_html(
            '<span style="color:#fff;background:{};padding:2px 8px;border-radius:9px">{}</span>',
            STATUS_COLOURS[incident.status],
            incident.get_status_display(),
        )

    @admin.action(description="Mark selected incidents as Confirmed")
    def mark_confirmed(self, request, queryset):
        self._set_status(request, queryset, Incident.Status.CONFIRMED)

    @admin.action(description="Mark selected incidents as Resolved")
    def mark_resolved(self, request, queryset):
        self._set_status(request, queryset, Incident.Status.RESOLVED)

    @admin.action(description="Mark selected incidents as Expired")
    def mark_expired(self, request, queryset):
        self._set_status(request, queryset, Incident.Status.EXPIRED)

    @transaction.atomic
    def _set_status(self, request, queryset, status):
        # Skip rows already in that status so the count and history reflect real changes
        rows = list(queryset.exclude(status=status).values_list("pk", "status"))
        StatusHistory.objects.bulk_create(
            StatusHistory(incident_id=pk, from_status=old, to_status=status, changed_by=request.user)
            for pk, old in rows
        )
        changed = Incident.objects.filter(pk__in=[pk for pk, _ in rows]).update(status=status)
        message = ngettext(
            "%(count)d incident marked as %(status)s.",
            "%(count)d incidents marked as %(status)s.",
            changed,
        ) % {"count": changed, "status": status.label}
        self.message_user(request, message, messages.SUCCESS)
