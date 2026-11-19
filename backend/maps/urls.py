from django.urls import path 
from .views import IncidentDetailView, IncidentList

urlpatterns = [
    path('incidents/', IncidentList.as_view(), name='incident_list'),
    path('incidents/<int:pk>/', IncidentDetailView.as_view(), name="incident_detail"),
]
