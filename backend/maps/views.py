from django.shortcuts import render
from django.http import JsonResponse

def incident_list(request):
    return JsonResponse([], safe=False)