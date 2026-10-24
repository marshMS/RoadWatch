from rest_framework import serializers

from core.models import StatusHistory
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
