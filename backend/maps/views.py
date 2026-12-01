import logging

from django.db import transaction
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.response import Response
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView

from ai.openrouter import verify_incident_category
from core.models import Incident
from moderation.models import AIAnalysis
from maps.serializers import (
    IncidentCreateSerializer,
    IncidentDetailViewSerializer,
    IncidentListSerializer,
    MyReportSerializer,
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

        # AI verifies the evidence; a moderator still decides the review status.
        # Keep the submission and its AI result together so the admin can show both.
        with transaction.atomic():
            incident = serializer.save(user=self.request.user)
            AIAnalysis.objects.create(
                incident=incident,
                status=AIAnalysis.Status.DONE,
                suggested_category=category,
                raw_response=result,
                completed_at=timezone.now(),
            )

class CategoryListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            [{"value": value, "label": label} for value, label in Incident.Category.choices]
        )

class MyReportViewSet(ModelViewSet):
    """
    The logged-in user's own reports, newest first.

    GET    /api/my-reports/        all my reports
    GET    /api/my-reports/<id>/   one of my reports
    DELETE /api/my-reports/<id>/   delete one of my reports
    """

    serializer_class = MyReportSerializer
    permission_classes = [IsAuthenticated]
    # reports are sent from the incidents endpoint, so here you can only read or delete
    http_method_names = ["get", "delete"]

    def get_queryset(self):
        # Only your own, so someone else's report gives 404
        return Incident.objects.filter(user=self.request.user)
