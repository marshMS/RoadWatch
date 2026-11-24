from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from core.models import Incident
from reports.dashboard import build_dashboard
from reports.models import Report
from reports.permissions import IsAdministrator
from reports.serializers import DashboardSerializer, IncidentFeatureSerializer, ReportFeatureSerializer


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
    """Every incident and report as one GeoJSON collection, for the administrator map."""

    def get(self, request):
        context = {"request": request}
        incidents = IncidentFeatureSerializer(Incident.objects.select_related("category"), many=True, context=context)
        reports = ReportFeatureSerializer(Report.objects.select_related("category"), many=True, context=context)
        return Response({"type": "FeatureCollection", "features": [*incidents.data, *reports.data]})
