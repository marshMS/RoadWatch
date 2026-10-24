from django.urls import path

from reports import views

urlpatterns = [
    path("moderation/dashboard/", views.ModerationDashboardView.as_view(), name="moderation_dashboard"),
    path("moderation/map/", views.ModerationMapView.as_view(), name="moderation_map_data"),
]
