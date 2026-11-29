from django.db.models import Case, IntegerField, Q, Value, When
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from places.models import Area
from places.serializers import AreaSerializer

min_query_length = 2
max_result = 8

class AreaViewSet(ReadOnlyModelViewSet):
    serializer_class = AreaSerializer
    permission_classes = [AllowAny]   
    pagination_class = None           

    def get_queryset(self):
        areas = Area.objects.filter(is_active=True)

        if self.action != "list":
            return areas  

        query = self.request.query_params.get("q", "").strip()
        if len(query) < min_query_length:
            return areas.none()  

        return (
            areas.filter(Q(name__icontains=query) | Q(aliases__icontains=query))
            .annotate(
                rank=Case(
                    When(name__istartswith=query, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                )
            )
            .order_by("rank", "name")[:max_result]
        )