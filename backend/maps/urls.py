from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CategoryListView, IncidentViewSet, MyReportViewSet

router = DefaultRouter()
router.register("incidents", IncidentViewSet, basename="incident")
router.register("my-reports", MyReportViewSet, basename="my-report")

urlpatterns = router.urls + [
    path("categories/", CategoryListView.as_view(), name="category-list"),
]