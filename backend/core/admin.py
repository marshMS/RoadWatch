from django import forms
from django.contrib import admin, messages
from django.contrib.auth.models import Group
from django.db import models, transaction
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import ngettext

from core.models import Category, Incident, RepairRecord, StatusHistory

admin.site.site_header = "RoadWatch Dhaka moderation"
admin.site.site_title = "RoadWatch Dhaka admin"
admin.site.index_title = "Moderation dashboard"

# Groups stay hidden: there is a single administrator role for now
if admin.site.is_registered(Group):
    admin.site.unregister(Group)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_description = "The kinds of problem citizens can report. The app shows this same list."
    list_display = ["name", "slug", "incident_count"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}
    ordering = ["name"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(incident_count=Count("incidents"))

    @admin.display(description="Incidents", ordering="incident_count")
    def incident_count(self, category):
        return category.incident_count


class ReadOnlyAdminMixin:
    """For records written by the system; moderators can look but not touch."""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


def pill(value, label):
    """A status in one consistent style; colours live in admin.css."""
    return format_html('<span class="rw-pill rw-pill--{}">{}</span>', value, label)


@admin.display(description="Incident", ordering="incident__place_name")
def incident_link(obj):
    if obj.incident_id is None:
        return None
    url = reverse("admin:core_incident_change", args=[obj.incident_id])
    return format_html('<a href="{}">#{} {}</a>', url, obj.incident_id, obj.incident.place_name)


class StatusHistoryInline(ReadOnlyAdminMixin, admin.TabularInline):
    model = StatusHistory
    verbose_name_plural = "Status changes"
    fields = ["created_at", "from_status", "to_status", "changed_by", "note"]
    readonly_fields = fields


class RepairRecordInline(admin.TabularInline):
    model = RepairRecord
    verbose_name_plural = "Repairs"
    fields = ["stage", "note", "after_photo", "created_by", "created_at"]
    readonly_fields = ["created_by", "created_at"]
    extra = 0
    formfield_overrides = {models.TextField: {"widget": forms.Textarea(attrs={"rows": 2, "cols": 60})}}


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_description = (
        "One incident per problem on the road, built from nearby reports. Change the status as it moves: "
        "confirmed once someone has checked it, resolved when it is fixed."
    )
    list_display = [
        "id", "place_name", "category", "severity", "status_badge", "report_count", "last_seen",
    ]
    list_display_links = ["id", "place_name"]
    list_filter = ["status", "category", "severity"]
    list_select_related = ["category"]
    search_fields = ["place_name", "category__name"]
    actions = ["mark_confirmed", "mark_resolved", "mark_expired"]
    inlines = [StatusHistoryInline, RepairRecordInline]

    # Activity fields are driven by incoming reports, not by moderators
    readonly_fields = ["report_count", "first_seen", "last_seen"]
    fieldsets = [
        (None, {"fields": ["status", "category", "severity"]}),
        ("Where", {"fields": ["place_name", "latitude", "longitude"]}),
        ("Reports", {"fields": ["report_count", "first_seen", "last_seen"]}),
    ]

    def has_add_permission(self, request):
        # Incidents are created by merging reports, never by hand
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        incident = self.get_object(request, object_id)
        if incident is not None:
            extra_context = {
                **(extra_context or {}),
                "subtitle": f"#{incident.pk} {incident.place_name}",
                "map_points": self._map_points(incident),
            }
        return super().change_view(request, object_id, form_url, extra_context)

    @staticmethod
    def _map_points(incident):
        """The incident and where each of its reports was taken, for the page's mini map."""
        return {
            "incident": {
                "lat": incident.latitude,
                "lng": incident.longitude,
                "status": incident.status,
                "severity": incident.severity,
                "place": incident.place_name,
            },
            "reports": [
                {
                    "lat": report.latitude,
                    "lng": report.longitude,
                    "reference": f"R-{report.pk}",
                    "category_name": report.category.name,
                    "review_label": report.get_review_status_display(),
                    "photo": report.photo.url,
                    "created_at": report.created_at.isoformat(),
                    "url": reverse("admin:reports_report_change", args=[report.pk]),
                }
                for report in incident.reports.select_related("category")
            ],
        }

    def save_model(self, request, obj, form, change):
        if change and "status" in form.changed_data:
            StatusHistory.objects.create(
                incident=obj,
                from_status=form.initial["status"],
                to_status=obj.status,
                changed_by=request.user,
            )
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        if formset.model is RepairRecord:
            for record_form in formset.extra_forms:
                if record_form.has_changed():
                    record_form.instance.created_by = request.user
        super().save_formset(request, form, formset, change)

    @admin.display(description="Status", ordering="status")
    def status_badge(self, incident):
        return pill(incident.status, incident.get_status_display())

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


@admin.register(StatusHistory)
class StatusHistoryAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_description = "Every status change, who made it and when. Written by the system; nothing to edit here."
    list_display = ["created_at", incident_link, "change", "changed_by", "note"]
    list_filter = ["to_status", "created_at"]
    list_select_related = ["incident", "changed_by"]
    search_fields = ["incident__place_name", "note"]

    @admin.display(description="Change")
    def change(self, entry):
        return str(entry)


@admin.register(RepairRecord)
class RepairRecordAdmin(admin.ModelAdmin):
    list_description = "Repair steps logged against incidents. Add them from the incident's own page as work moves on."
    list_display = ["created_at", incident_link, "stage", "note", "created_by"]
    list_filter = ["stage", "created_at"]
    list_select_related = ["incident", "created_by"]
    search_fields = ["incident__place_name", "note"]
    autocomplete_fields = ["incident"]
    readonly_fields = ["created_by", "created_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
