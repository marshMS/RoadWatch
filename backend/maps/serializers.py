from rest_framework import serializers
from maps.models import Incident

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
            "photo",
            "latitude", "longitude",
            "resolved",
        ]

class FeedSerializer(serializers.ModelSerializer):
    """One post in the home feed. It has no user, so every report stays anonymous"""

    category_name = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "title",
            "description",
            "category", "category_name",
            "photo",
            "latitude", "longitude",
            "created_at",
        ]

class IncidentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = ["id", "title", "description", "category", "photo", "latitude", "longitude"]
        # every new report needs a photo
        read_only_fields = ["id"]
        extra_kwargs = {
            "photo": {"required": True, "allow_empty_file": False},
            "title": {"required": False},
        }


class ResolveIncidentSerializer(serializers.Serializer):
    """The new photo sent to POST /api/incidents/<id>/resolve/"""

    photo = serializers.ImageField(allow_empty_file=False)


class MyReportSerializer(serializers.ModelSerializer):
    """One of the logged-in user's own reports"""

    category_name = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "title", "description",
            "category", "category_name",
            "photo",
            "latitude", "longitude",
            "resolved",
        ]

