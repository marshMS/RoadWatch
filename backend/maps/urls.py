from django.urls import path 
from . import views 

urlpatterns = [
    path('incidents/', views.incident_list, name='incident_list'),
    path('incidents/<int:pk>/', views.incident_detail, name="incident_detail"),
]
