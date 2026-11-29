from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CategoryListView, IncidentViewSet

router = DefaultRouter()
router.register("incidents", IncidentViewSet, basename="incident")

urlpatterns = router.urls + [
    path("categories/", CategoryListView.as_view(), name="category-list"),
]