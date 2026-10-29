from django.urls import path

from reports import views

urlpatterns = [
    path("auth/login/", views.AdministratorLoginView.as_view(), name="administrator_login"),
    path("auth/logout/", views.LogoutView.as_view(), name="administrator_logout"),
    path("moderation/dashboard/", views.ModerationDashboardView.as_view(), name="moderation_dashboard"),
    path("moderation/map/", views.ModerationMapView.as_view(), name="moderation_map_data"),
]
