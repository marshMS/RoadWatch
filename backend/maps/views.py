from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response

from core.models import Incident
from maps.filters import IncidentFilter
from maps.serializers import IncidentPropertiesSerializer


def incident_to_feature(incident):
    return {    "type": "Feature",
                "id": incident.id,
                "geometry": {
                    "type": "Point",
                    # GeoJSON order: longitude first, then latitude
                    "coordinates": [incident.longitude, incident.latitude],
                },
                "properties": IncidentPropertiesSerializer(incident).data,
            }


class IncidentList(APIView):
    def get(self, request):
        incidents = Incident.objects.select_related("category")
        
        filterset = IncidentFilter(request.GET, queryset=incidents)
        if not filterset.is_valid():
            return Response(filterset.errors, status=400)
        
        features = [incident_to_feature(incident) for incident in filterset.qs]
        
        return Response({
            "type": "FeatureCollection",
            "features": features,
        })
        

class IncidentDetailView(APIView):
    def get(self, request, pk):
        incident = get_object_or_404(Incident.objects.select_related("category"), pk=pk)
        return Response(incident_to_feature(incident))

     