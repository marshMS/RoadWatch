from django.urls import reverse
from rest_framework import serializers

from core.models import Incident
from moderation.models import StatusHistory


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


class PendingIncidentSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="get_category_display")
    received_at = serializers.DateTimeField(source="review.received_at")

    class Meta:
        model = Incident
        fields = ["id", "title", "category", "category_name", "photo", "received_at"]


class StatusChangeSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="incident.title")
    changed_by = serializers.SerializerMethodField()

    class Meta:
        model = StatusHistory
        fields = ["id", "incident", "title", "from_status", "to_status", "changed_by", "created_at"]

    def get_changed_by(self, entry):
        # Empty when the system made the change
        user = entry.changed_by
        return user and (user.get_full_name() or user.get_username())


class DashboardSerializer(serializers.Serializer):
    """Read-only view of moderation.dashboard.build_dashboard()."""

    days = serializers.ListField(child=serializers.DateField())
    pending_reports = serializers.IntegerField(source="pending_count")
    oldest_pending_at = serializers.DateTimeField(allow_null=True)
    new_reports = TrendSerializer()
    reviewed = TrendSerializer()
    resolved = TrendSerializer()
    active_incidents = serializers.IntegerField()
    incident_total = serializers.IntegerField()
    incidents_by_status = StatusShareSerializer(source="status_breakdown", many=True)
    ai_agreement = RateSerializer()
    acceptance = RateSerializer()
    oldest_pending = PendingIncidentSerializer(many=True)
    recent_changes = StatusChangeSerializer(many=True)


class IncidentFeatureSerializer(serializers.ModelSerializer):
    """An incident as a GeoJSON point, with what the admin map needs to colour and size it."""

    category_name = serializers.CharField(source="get_category_display")
    status = serializers.CharField(source="review.status")
    status_label = serializers.CharField(source="review.get_status_display")
    severity = serializers.IntegerField(source="review.severity", allow_null=True)
    severity_label = serializers.SerializerMethodField()
    received_at = serializers.DateTimeField(source="review.received_at")
    admin_url = serializers.SerializerMethodField()

    class Meta:
        model = Incident
        fields = [
            "id", "title", "category", "category_name", "status", "status_label",
            "severity", "severity_label", "photo", "received_at", "admin_url",
        ]

    def to_representation(self, incident):
        return {
            "type": "Feature",
            # GeoJSON order: longitude first
            "geometry": {"type": "Point", "coordinates": [incident.longitude, incident.latitude]},
            "properties": super().to_representation(incident),
        }

    def get_severity_label(self, incident):
        return incident.review.get_severity_display() if incident.review.severity else None

    def get_admin_url(self, incident):
        return reverse("admin:core_incident_change", args=[incident.pk])
