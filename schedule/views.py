from django.db import DatabaseError
from django.http import JsonResponse
from django.shortcuts import render

from .models import DoctorSchedule


def schedule(request):
    doctors = DoctorSchedule.objects.all().order_by("start_time")
    return render(request, "index.html", {"doctors": doctors})


def health(request):
    try:
        DoctorSchedule.objects.exists()
        return JsonResponse({"status": "ok"})
    except DatabaseError:
        return JsonResponse({"status": "error"}, status=503)