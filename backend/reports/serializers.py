from django.urls import reverse
from rest_framework import serializers

from core.models import Incident, StatusHistory
from reports.models import Report


class TrendSerializer(serializers.Serializer):
    current = serializers.IntegerField()
    previous = serializers.IntegerField()
    change_percent = serializers.IntegerField(source="change", allow_null=True)
    daily = serializers.ListField(source="series", child=serializers.IntegerField())


class RateSerializer(serializers.Serializer):
    percent = serializers.IntegerField(allow_null=True)
    total = serializers.IntegerField()


class StatusShareSerializer(serializers.Serializer):
    status = serializers.CharField()
    label = serializers.CharField()
    count = serializers.IntegerField()
    percent = serializers.IntegerField()


class PendingReportSerializer(serializers.ModelSerializer):
    reference = serializers.SerializerMethodField()
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    category_name = serializers.CharField(source="category.name")
    place_name = serializers.CharField(source="incident.place_name", default=None)

    class Meta:
        model = Report
        fields = ["id", "reference", "category", "category_name", "place_name", "photo", "created_at"]

    def get_reference(self, report):
        return f"R-{report.pk}"


class StatusChangeSerializer(serializers.ModelSerializer):
    place_name = serializers.CharField(source="incident.place_name")
    changed_by = serializers.SerializerMethodField()

    class Meta:
        model = StatusHistory
        fields = ["id", "incident", "place_name", "from_status", "to_status", "changed_by", "created_at"]

    def get_changed_by(self, entry):
        # Empty when the system made the change
        user = entry.changed_by
        return user and (user.get_full_name() or user.get_username())


class DashboardSerializer(serializers.Serializer):
    """Read-only view of reports.dashboard.build_dashboard()."""

    days = serializers.ListField(child=serializers.DateField())
    pending_reports = serializers.IntegerField(source="pending_count")
    oldest_pending_at = serializers.DateTimeField(allow_null=True)
    new_reports = TrendSerializer()
    reviewed = TrendSerializer()
    new_incidents = TrendSerializer()
    resolved = TrendSerializer()
    active_incidents = serializers.IntegerField()
    incident_total = serializers.IntegerField()
    incidents_by_status = StatusShareSerializer(source="status_breakdown", many=True)
    ai_agreement = RateSerializer()
    acceptance = RateSerializer()
    oldest_pending = PendingReportSerializer(many=True)
    recent_changes = StatusChangeSerializer(many=True)


class PointFeatureSerializer(serializers.ModelSerializer):
    """A row with latitude/longitude as a GeoJSON point; subclasses name their `kind`."""

    kind = None

    def to_representation(self, instance):
        return {
            "type": "Feature",
            # GeoJSON order: longitude first
            "geometry": {"type": "Point", "coordinates": [instance.longitude, instance.latitude]},
            "properties": {"kind": self.kind, **super().to_representation(instance)},
        }


class IncidentFeatureSerializer(PointFeatureSerializer):
    kind = "incident"
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    category_name = serializers.CharField(source="category.name")
    status_label = serializers.CharField(source="get_status_display")
    severity_label = serializers.CharField(source="get_severity_display")
    admin_url = serializers.SerializerMethodField()

    class Meta:
        model = Incident
        fields = [
            "id", "place_name", "category", "category_name", "status", "status_label",
            "severity", "severity_label", "report_count", "last_seen", "admin_url",
        ]

    def get_admin_url(self, incident):
        return reverse("admin:core_incident_change", args=[incident.pk])


class ReportFeatureSerializer(PointFeatureSerializer):
    kind = "report"
    reference = serializers.SerializerMethodField()
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    category_name = serializers.CharField(source="category.name")
    review_label = serializers.CharField(source="get_review_status_display")
    incident_id = serializers.IntegerField(read_only=True, allow_null=True)
    admin_url = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            "id", "reference", "category", "category_name", "review_status", "review_label",
            "incident_id", "photo", "created_at", "admin_url",
        ]

    def get_reference(self, report):
        return f"R-{report.pk}"

    def get_admin_url(self, report):
        return reverse("admin:reports_report_change", args=[report.pk])


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
