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
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["category"]

    def get_serializer_class(self):
        if self.action == "list":
            return IncidentListSerializer
        if self.action == "retrieve":
            return IncidentDetailViewSerializer
        return IncidentCreateSerializer

    def perform_create(self, serializer):
        # the reporter is the logged-in user, never sent by the app
        serializer.save(user=self.request.user)

