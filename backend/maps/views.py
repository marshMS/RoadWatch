from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.viewsets import ModelViewSet

from core.models import Incident
from maps.serializers import (
    IncidentCreateSerializer,
    IncidentDetailViewSerializer,
    IncidentListSerializer,
)


class IncidentViewSet(ModelViewSet):
    queryset = Incident.objects.all()
    # anyone can view the Incedent; changes need login
    permission_classes = [IsAuthenticatedOrReadOnly]
    # /api/incidents/?category=pothole
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category"]

    def get_serializer_class(self):
        if self.action == "list":
            return IncidentListSerializer
        if self.action == "retrieve":
            return IncidentDetailViewSerializer
        return IncidentCreateSerializer 
