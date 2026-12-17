import logging

from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from ai.openrouter import verify_incident_category
from maps.ai.resolve import check_resolved
from maps.models import Incident, ResolveAttempt
from maps.serializers import (
    IncidentCreateSerializer,
    IncidentDetailViewSerializer,
    IncidentListSerializer,
    MyReportSerializer,
    ResolveIncidentSerializer,
    FeedSerializer,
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

    def get_queryset(self):
        # The map only shows problems that are still there; a resolved incident can still be opened by its id
        if self.action == "list":
            return Incident.objects.filter(resolved=False)
        return Incident.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return IncidentListSerializer
        if self.action == "retrieve":
            return IncidentDetailViewSerializer
        return IncidentCreateSerializer

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def feed(self, request):
        """
        GET /api/incidents/feed/   (anyone)

        The newest 20 open incidents for the home feed, newest first.
        Works with ?category= like the list.
        """
        incidents = self.filter_queryset(Incident.objects.filter(resolved=False))
        incidents = incidents.order_by("-created_at", "-id")[:20]
        serializer = FeedSerializer(incidents, many=True, context={"request": request})
        return Response(serializer.data)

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

        # The AI agrees the photo shows this category, so save the report
        serializer.save(user=self.request.user, title=category_label)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def resolve(self, request, pk=None):
        """
        POST /api/incidents/<id>/resolve/   (logged-in users only)

        Send a new photo of the place as "photo". The AI compares it with the report's photo;
        if it is the same place and the problem looks fixed, the incident is marked resolved.
        Every answer from the AI is saved as a ResolveAttempt, with the photo and who sent it.
        """
        incident = self.get_object()

        if incident.resolved:
            raise ValidationError({"detail": "This incident is already resolved."})
        if not incident.photo:
            raise ValidationError({"detail": "This incident has no photo to compare with."})

        serializer = ResolveIncidentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        photo = serializer.validated_data["photo"]

        try:
            result = check_resolved(incident, photo)
        except Exception as exc:
            # No answer from the AI, so nothing is saved
            logger.exception("AI resolve check failed")
            raise AIVerificationUnavailable() from exc

        is_resolved = result["status"] == ResolveAttempt.Status.RESOLVED

        # Keep the attempt whatever the answer, and mark the incident resolved only on RESOLVED
        with transaction.atomic():
            attempt = ResolveAttempt.objects.create(
                incident=incident,
                user=request.user,
                photo=photo,
                status=result["status"],
                reason=result["reason"],
            )
            if is_resolved:
                incident.resolved = True
                incident.save(update_fields=["resolved"])

        # 400 when it is not the same place, not fixed, or unclear: the incident stays open
        return Response(
            {"resolved": is_resolved, "attempt_id": attempt.id, "verification": result},
            status=200 if is_resolved else 400,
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