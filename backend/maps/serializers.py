from rest_framework import serializers
from core.models import Incident

class IncidentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = ["id", "title", "category", "latitude", "longitude"]


class IncidentDetailViewSerializer(serializers.ModelSerializer):
    # the readable label, e.g. "Road digging" for road_digging
    category_name = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "title", "description",
            "category", "category_name",
            "latitude", "longitude",
        ]


class IncidentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = ["id", "title", "description", "category", "latitude", "longitude"]
