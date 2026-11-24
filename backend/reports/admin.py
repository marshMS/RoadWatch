from django.contrib import admin, messages
from django.db.models import Case, F, Q, Value, When
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import ngettext

from core.admin import ReadOnlyAdminMixin, incident_link, pill
from reports.forms import RejectReportsForm
from reports.models import AIAnalysis, Report
from reports.services import review_reports

# The citizen's evidence; moderators can correct the category or incident, not this
EVIDENCE_FIELDS = ["photo_preview", "description", "user", "created_at", "latitude", "longitude", "gps_accuracy_m"]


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


class AIAnalysisInline(ReadOnlyAdminMixin, admin.StackedInline):
    model = AIAnalysis
    fields = ["status", "suggested_category", "suggested_severity", "confidence", "completed_at", "raw_response"]
    readonly_fields = fields


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_description = (
        "Reports from the app, pending ones first. Accept a report to count it towards its incident, "
        "or reject it with a note the reporter will see."
    )
    list_display = [
        "reference", "thumbnail", "category", incident_link, "reporter",
        "review_badge", "ai_suggestion", "created_at",
    ]
    list_display_links = ["reference", "thumbnail"]
    list_filter = ["review_status", AICheckFilter, "category", "created_at"]
    list_select_related = ["category", "incident", "user", "ai_analysis__suggested_category"]
    search_fields = ["description", "user__full_name", "user__email", "incident__place_name"]
    autocomplete_fields = ["incident"]
    actions = ["accept_reports", "reject_reports"]
    inlines = [AIAnalysisInline]

    readonly_fields = [*EVIDENCE_FIELDS, "review_status", "reviewed_by", "reviewed_at"]
    fieldsets = [
        (None, {"fields": ["photo_preview", "category", "incident", "description"]}),
        ("Reporter", {"fields": ["user", "created_at", "latitude", "longitude", "gps_accuracy_m"]}),
        ("Review", {"fields": ["review_status", "reviewed_by", "reviewed_at", "moderator_note"]}),
    ]

    def get_ordering(self, request):
        # The review queue: pending reports first, then everything newest first
        pending_first = Case(When(review_status=Report.ReviewStatus.PENDING, then=Value(0)), default=Value(1))
        return [pending_first, "-created_at"]

    def has_add_permission(self, request):
        # Reports only come from the app
        return False

    @admin.display(description="Report", ordering="pk")
    def reference(self, report):
        return f"R-{report.pk}"

    @admin.display(description="Photo")
    def thumbnail(self, report):
        return format_html('<img class="rw-thumb" src="{}" alt="">', report.photo.url)

    @admin.display(description="Photo")
    def photo_preview(self, report):
        return format_html('<img class="rw-photo" src="{}" alt="">', report.photo.url)

    @admin.display(description="Reporter", ordering="user__full_name", empty_value="Deleted account")
    def reporter(self, report):
        return report.user and (report.user.get_full_name() or report.user.email)

    @admin.display(description="Review", ordering="review_status")
    def review_badge(self, report):
        return pill(report.review_status, report.get_review_status_display())

    @admin.display(description="AI suggestion")
    def ai_suggestion(self, report):
        analysis = getattr(report, "ai_analysis", None)
        if analysis is None or analysis.status != AIAnalysis.Status.DONE:
            return analysis.get_status_display() if analysis else None
        label = str(analysis.suggested_category)
        if analysis.confidence is not None:
            label = f"{label} · {analysis.confidence:.0%}"
        if analysis.suggested_category_id != report.category_id:
            # Flag disagreements so moderators look twice
            return format_html('<span class="rw-flag" title="Differs from the reporter">{}</span>', label)
        return label

    @admin.action(description="Accept selected reports")
    def accept_reports(self, request, queryset):
        changed = review_reports(queryset, Report.ReviewStatus.ACCEPTED, request.user)
        message = ngettext("%d report accepted.", "%d reports accepted.", changed) % changed
        self.message_user(request, message, messages.SUCCESS)

    @admin.action(description="Reject selected reports…")
    def reject_reports(self, request, queryset):
        pending = queryset.filter(review_status=Report.ReviewStatus.PENDING)
        if not pending.exists():
            self.message_user(request, "No pending reports selected.", messages.WARNING)
            return None

        # First visit shows the note form; the confirmed submit carries "confirm"
        form = RejectReportsForm(request.POST if "confirm" in request.POST else None)
        if form.is_valid():
            changed = review_reports(pending, Report.ReviewStatus.REJECTED, request.user, form.cleaned_data["note"])
            message = ngettext("%d report rejected.", "%d reports rejected.", changed) % changed
            self.message_user(request, message, messages.SUCCESS)
            return None

        return TemplateResponse(request, "admin/reports/report/reject_reports.html", {
            **self.admin_site.each_context(request),
            "title": "Reject reports",
            "opts": self.opts,
            "reports": pending.select_related("category", "incident"),
            "form": form,
        })


@admin.register(AIAnalysis)
class AIAnalysisAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_description = "What the AI made of each photo. It only suggests; it never changes a report by itself."
    list_display = ["report_link", "status", "suggested_category", "suggested_severity", "confidence_percent", "completed_at"]
    list_filter = ["status", "suggested_category"]
    list_select_related = ["report__category", "suggested_category"]
    search_fields = ["report__description", "report__incident__place_name"]

    @admin.display(description="Report", ordering="report")
    def report_link(self, analysis):
        url = reverse("admin:reports_report_change", args=[analysis.report_id])
        return format_html('<a href="{}">{}</a>', url, analysis.report)

    @admin.display(description="Confidence", ordering="confidence")
    def confidence_percent(self, analysis):
        return None if analysis.confidence is None else f"{analysis.confidence:.0%}"
