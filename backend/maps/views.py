from rest_framework.decorators import api_view
from rest_framework.response import Response
from core.models import Incident
from maps.serializers import IncidentPropertiesSerializer
from maps.filters import IncidentFilter

@api_view(["Get"])
def incident_list(request):
    incidents = Incident.objects.select_related("category")

    filterset = IncidentFilter(request.GET, queryset=incidents)
    if not filterset.is_valid():
        return Response(filterset.errors, status=400)
    incidents = filterset.qs

    features = []
    for incident in incidents:
        features.append({
            "type": "Feature",
            "id": incident.id,
            "geometry": {
                "type": "Point",
                # GeoJSON order: longitude first, then latitude
                "coordinates": [incident.longitude, incident.latitude],
            },
            "properties": IncidentPropertiesSerializer(incident).data,
        })

    return Response({
        "type": "FeatureCollection",
        "features": features,
    })