from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Incident
from moderation.dashboard import build_dashboard
from moderation.permissions import IsAdministrator
from moderation.serializers import DashboardSerializer, IncidentFeatureSerializer


class ModerationAPIView(APIView):
    """Administrators only. JWT for the mobile app, the session for the browser."""

    # JWT first so anonymous callers get a 401 with a WWW-Authenticate header
    authentication_classes = [JWTAuthentication, SessionAuthentication]
    permission_classes = [IsAdministrator]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "moderation"


class ModerationDashboardView(ModerationAPIView):
    """The admin dashboard's numbers as JSON, for administrators on mobile."""

    def get(self, request):
        serializer = DashboardSerializer(build_dashboard(), context={"request": request})
        return Response(serializer.data)


class ModerationMapView(ModerationAPIView):
    """Every incident as one GeoJSON collection, for the administrator map."""

    def get(self, request):
        incidents = Incident.objects.select_related("review")
        features = IncidentFeatureSerializer(incidents, many=True, context={"request": request})
        return Response({"type": "FeatureCollection", "features": features.data})
