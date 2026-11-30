from rest_framework import serializers
from places.models import Area


class AreaSerializer(serializers.ModelSerializer):
    kind_name = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = Area
        fields = [
            "id",
            "name",
            "kind", "kind_name",
            "min_lat", "max_lat",
            "min_lng", "max_lng",
        ]