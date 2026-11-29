import logging

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.viewsets import ModelViewSet

from ai.openrouter import verify_incident_category
from core.models import Incident
from maps.serializers import (
    IncidentCreateSerializer,
    IncidentDetailViewSerializer,
    IncidentListSerializer,
)


logger = logging.getLogger(__name__)


class AIVerificationUnavailable(APIException):
    status_code = 503
    default_detail = "AI verification is currently unavailable."
    default_code = "ai_verification_unavailable"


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
        image = serializer.validated_data["photo"]
        category = serializer.validated_data["category"]

        category_label = Incident.Category(category).label

        try:
            result = verify_incident_category(
                image,
                category_label,
            )
        except Exception as exc:
            logger.exception("AI verification failed")
            raise AIVerificationUnavailable() from exc

        if result["status"] != "MATCH":
            raise ValidationError({
                "verification": result,
            })

        # Save only after successful AI verification
        serializer.save(user=self.request.user)

