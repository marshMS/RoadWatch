from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from reports.dashboard import build_dashboard
from reports.serializers import DashboardSerializer


class ModerationDashboardView(APIView):
    """The admin dashboard's numbers as JSON, for staff on mobile."""

    permission_classes = [IsAdminUser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "moderation"

    def get(self, request):
        serializer = DashboardSerializer(build_dashboard(), context={"request": request})
        return Response(serializer.data)
