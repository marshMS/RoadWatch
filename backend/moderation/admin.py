from math import cos, radians

from django import forms
from django.contrib import admin, messages
from django.contrib.auth.models import Group
from django.db import models
from django.db.models import Case, F, Q, Value, When
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import ngettext

from core.admin import IncidentAdmin as CoreIncidentAdmin
from core.models import Incident
from moderation.forms import RejectIncidentsForm
from moderation.models import AIAnalysis, RepairRecord, Review, Status, StatusHistory
from moderation.services import set_status

# Other reports this close to an incident may be the same problem
NEARBY_METRES = 300
METRES_PER_DEGREE = 111_320

# Groups stay hidden: there is a single administrator role for now
if admin.site.is_registered(Group):
    admin.site.unregister(Group)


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


@admin.display(description="Incident", ordering="incident__title")
def incident_link(obj):
    url = reverse("admin:core_incident_change", args=[obj.incident_id])
    return format_html('<a href="{}">#{} {}</a>', url, obj.incident_id, obj.incident.title)


class AICheckFilter(admin.SimpleListFilter):
    title = "AI check"
    parameter_name = "ai"

    def lookups(self, request, model_admin):
        return [("agrees", "Agrees"), ("disagrees", "Disagrees"), ("unchecked", "Not checked yet")]

    def queryset(self, request, queryset):
        done = Q(ai_analysis__status=AIAnalysis.Status.DONE)
        same = Q(ai_analysis__suggested_category=F("category"))
        if self.value() == "agrees":
            return queryset.filter(done & same)
        if self.value() == "disagrees":
            return queryset.filter(done).exclude(same)
        if self.value() == "unchecked":
            return queryset.exclude(done)
        return queryset


class ReviewInline(admin.StackedInline):
    model = Review
    verbose_name = verbose_name_plural = "Review"
    fields = ["status", "severity", "received_at"]
    readonly_fields = ["received_at"]
    can_delete = False


class AIAnalysisInline(ReadOnlyAdminMixin, admin.StackedInline):
    model = AIAnalysis
    verbose_name = verbose_name_plural = "AI check"
    fields = ["status", "suggested_category", "suggested_severity", "confidence", "completed_at", "raw_response"]
    readonly_fields = fields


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


# Replaces the plain registration in core.admin with the moderation tools
admin.site.unregister(Incident)


@admin.register(Incident)
class IncidentAdmin(CoreIncidentAdmin):
    list_description = (
        "Reports from the app, unconfirmed ones first. Confirm a report once it checks out, reject it with a "
        "reason, and move it on to resolved when the problem is fixed."
    )
    list_display = [
        "id", "thumbnail", "title", "category", "reporter", "status_pill", "severity", "ai_suggestion", "received",
    ]
    list_display_links = ["id", "thumbnail", "title"]
    list_filter = ["review__status", AICheckFilter, "category", "review__severity", "review__received_at"]
    list_select_related = ["user", "review", "ai_analysis"]
    actions = ["confirm_incidents", "reject_incidents", "resolve_incidents", "expire_incidents"]
    inlines = [ReviewInline, AIAnalysisInline, StatusHistoryInline, RepairRecordInline]

    # The reporter's evidence stays as sent; moderators can fix the title and category
    readonly_fields = ["photo_preview", "description", "user", "latitude", "longitude"]
    fields = None
    fieldsets = [
        (None, {"fields": ["photo_preview", "title", "category", "description"]}),
        ("Reporter", {"fields": ["user", "latitude", "longitude"]}),
    ]

    def get_ordering(self, request):
        unconfirmed_first = Case(When(review__status=Status.UNCONFIRMED, then=Value(0)), default=Value(1))
        return [unconfirmed_first, "-review__received_at"]

    def has_add_permission(self, request):
        # Incidents come from the app
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        incident = self.get_object(request, object_id)
        if incident is not None:
            extra_context = {
                **(extra_context or {}),
                "subtitle": f"#{incident.pk} {incident.title}",
                "map_points": self._map_points(incident),
            }
        return super().change_view(request, object_id, form_url, extra_context)

    @staticmethod
    def _map_points(incident):
        """This incident and other reports close enough to be the same problem, for the page's mini map."""
        lat_span = NEARBY_METRES / METRES_PER_DEGREE
        lng_span = lat_span / cos(radians(incident.latitude))
        nearby = (
            Incident.objects.exclude(pk=incident.pk)
            .filter(
                latitude__range=(incident.latitude - lat_span, incident.latitude + lat_span),
                longitude__range=(incident.longitude - lng_span, incident.longitude + lng_span),
            )
            .select_related("review")[:50]
        )

        def point(item):
            return {
                "lat": item.latitude,
                "lng": item.longitude,
                "title": item.title,
                "status": item.review.status,
                "status_label": item.review.get_status_display(),
                "severity": item.review.severity,
                "url": reverse("admin:core_incident_change", args=[item.pk]),
            }

        return {"incident": point(incident), "nearby": [point(item) for item in nearby], "radius": NEARBY_METRES}

    def save_formset(self, request, form, formset, change):
        if formset.model is Review:
            self._record_status_change(request, formset)
        elif formset.model is RepairRecord:
            for record_form in formset.extra_forms:
                if record_form.has_changed():
                    record_form.instance.created_by = request.user
        super().save_formset(request, form, formset, change)

    @staticmethod
    def _record_status_change(request, formset):
        for review_form in formset.initial_forms:
            if "status" in review_form.changed_data:
                StatusHistory.objects.create(
                    incident=review_form.instance.incident,
                    from_status=review_form.initial["status"],
                    to_status=review_form.cleaned_data["status"],
                    changed_by=request.user,
                )

    @admin.display(description="Photo")
    def thumbnail(self, incident):
        if not incident.photo:
            return None
        return format_html('<img class="rw-thumb" src="{}" alt="">', incident.photo.url)

    @admin.display(description="Photo")
    def photo_preview(self, incident):
        if not incident.photo:
            return "No photo"
        return format_html('<img class="rw-photo" src="{}" alt="">', incident.photo.url)

    @admin.display(description="Reporter", ordering="user__full_name", empty_value="Deleted account")
    def reporter(self, incident):
        return incident.user and (incident.user.get_full_name() or incident.user.email)

    @admin.display(description="Status", ordering="review__status")
    def status_pill(self, incident):
        return pill(incident.review.status, incident.review.get_status_display())

    @admin.display(description="Severity", ordering="review__severity", empty_value="Not set")
    def severity(self, incident):
        return incident.review.get_severity_display() if incident.review.severity else None

    @admin.display(description="Received", ordering="review__received_at")
    def received(self, incident):
        return incident.review.received_at

    @admin.display(description="AI suggestion")
    def ai_suggestion(self, incident):
        analysis = getattr(incident, "ai_analysis", None)
        if analysis is None or analysis.status != AIAnalysis.Status.DONE:
            return analysis.get_status_display() if analysis else None
        label = analysis.get_suggested_category_display()
        if analysis.confidence is not None:
            label = f"{label} · {analysis.confidence:.0%}"
        if analysis.suggested_category != incident.category:
            # Flag disagreements so moderators look twice
            return format_html('<span class="rw-flag" title="Differs from the reporter">{}</span>', label)
        return label

    @admin.action(description="Confirm selected incidents")
    def confirm_incidents(self, request, queryset):
        self._set_status(request, queryset, Status.CONFIRMED)

    @admin.action(description="Reject selected incidents…")
    def reject_incidents(self, request, queryset):
        # First visit shows the reason form; the confirmed submit carries "confirm"
        form = RejectIncidentsForm(request.POST if "confirm" in request.POST else None)
        if form.is_valid():
            self._set_status(request, queryset, Status.REJECTED, form.cleaned_data["note"])
            return None
        return TemplateResponse(request, "admin/moderation/reject_incidents.html", {
            **self.admin_site.each_context(request),
            "title": "Reject incidents",
            "opts": self.opts,
            "incidents": queryset,
            "form": form,
        })

    @admin.action(description="Mark selected incidents as Resolved")
    def resolve_incidents(self, request, queryset):
        self._set_status(request, queryset, Status.RESOLVED)

    @admin.action(description="Mark selected incidents as Expired")
    def expire_incidents(self, request, queryset):
        self._set_status(request, queryset, Status.EXPIRED)

    def _set_status(self, request, queryset, status, note=""):
        changed = set_status(queryset, status, request.user, note)
        message = ngettext(
            "%(count)d incident marked as %(status)s.",
            "%(count)d incidents marked as %(status)s.",
            changed,
        ) % {"count": changed, "status": status.label}
        self.message_user(request, message, messages.SUCCESS)


@admin.register(AIAnalysis)
class AIAnalysisAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_description = "What the AI made of each photo. It only suggests; it never changes an incident by itself."
    list_display = [incident_link, "status", "suggested_category", "suggested_severity", "confidence_percent", "completed_at"]
    list_filter = ["status", "suggested_category"]
    list_select_related = ["incident"]
    search_fields = ["incident__title", "incident__description"]

    @admin.display(description="Confidence", ordering="confidence")
    def confidence_percent(self, analysis):
        return None if analysis.confidence is None else f"{analysis.confidence:.0%}"


@admin.register(StatusHistory)
class StatusHistoryAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_description = "Every status change, who made it and when. Written by the system; nothing to edit here."
    list_display = ["created_at", incident_link, "change", "changed_by", "note"]
    list_filter = ["to_status", "created_at"]
    list_select_related = ["incident", "changed_by"]
    search_fields = ["incident__title", "note"]

    @admin.display(description="Change")
    def change(self, entry):
        return str(entry)


@admin.register(RepairRecord)
class RepairRecordAdmin(admin.ModelAdmin):
    list_description = "Repair steps logged against incidents. Add them from the incident's own page as work moves on."
    list_display = ["created_at", incident_link, "stage", "note", "created_by"]
    list_filter = ["stage", "created_at"]
    list_select_related = ["incident", "created_by"]
    search_fields = ["incident__title", "note"]
    autocomplete_fields = ["incident"]
    readonly_fields = ["created_by", "created_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
