from rest_framework import serializers
from core.models import Category, Incident

class IncidentPropertiesSerializer(serializers.ModelSerializer):
    # read s field through the ForeignKey
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    # using Django's get_..._display() method
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    severity_label = serializers.CharField(source="get_severity_display", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "category", "category_name",
            "severity", "severity_label",
            "status", "status_label",
            "place_name", "report_count",
            "first_seen", "last_seen",
        ]

        