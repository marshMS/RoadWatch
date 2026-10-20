from datetime import timedelta

import django_filters
from django.utils import timezone

from core.models import Incident

class CharInFilter(django_filters.BaseInFilter, django_filters.CharFilter):
    """Accepts a comma-separated list: ?category=waterlogging,pothole"""

class IncidentFilter(django_filters.FilterSet):
    # list filters, matched through the ForeignKey
    category = CharInFilter(field_name="category__slug", lookup_expr="in")
    status = CharInFilter(field_name="status", lookup_expr="in")

    # one-sides comparisons
    min_severity = django_filters.NumberFilter(field_name="severity", lookup_expr="gte")
    min_lat = django_filters.NumberFilter(field_name="latitude", lookup_expr="gte")
    max_lat = django_filters.NumberFilter(field_name="latitude", lookup_expr="lte")
    min_lng = django_filters.NumberFilter(field_name="longitude", lookup_expr="gte")
    max_lng = django_filters.NumberFilter(field_name="longitude", lookup_expr="lte")

    since_hours = django_filters.NumberFilter(method="filter_since_when_hours")

    def filter_since_when_hours(self, queryset, name, value):
        cutoff = timezone.now() - timedelta(hours=float(value))
        return queryset.filter(last_seen__gte=cutoff)

    class Meta:
        model = Incident
        fields = []     # every filter is declared above
        