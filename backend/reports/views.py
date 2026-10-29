from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from core.models import Incident
from reports.dashboard import build_dashboard
from reports.models import Report
from reports.permissions import IsAdministrator
from reports.serializers import (
    DashboardSerializer,
    IncidentFeatureSerializer,
    LoginSerializer,
    ReportFeatureSerializer,
)


class ModerationDashboardView(APIView):
    """The admin dashboard's numbers as JSON, for administrators on mobile."""

    permission_classes = [IsAdministrator]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "moderation"

    def get(self, request):
        serializer = DashboardSerializer(build_dashboard(), context={"request": request})
        return Response(serializer.data)


class ModerationMapView(APIView):
    """Every incident and report as one GeoJSON collection, for the administrator map."""

    permission_classes = [IsAdministrator]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "moderation"

    def get(self, request):
        context = {"request": request}
        incidents = IncidentFeatureSerializer(Incident.objects.select_related("category"), many=True, context=context)
        reports = ReportFeatureSerializer(Report.objects.select_related("category"), many=True, context=context)
        return Response({"type": "FeatureCollection", "features": [*incidents.data, *reports.data]})


class AdministratorLoginView(APIView):
    """Trade an administrator's username and password for a token the mobile app can keep."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            return Response({"detail": "Wrong username or password."}, status=status.HTTP_400_BAD_REQUEST)
        if not user.is_superuser:
            return Response({"detail": "Only administrators can sign in."}, status=status.HTTP_403_FORBIDDEN)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": {"username": user.get_username(), "is_superuser": True}})


class LogoutView(APIView):
    """Forget the caller's token, so a lost phone can't keep using it."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
