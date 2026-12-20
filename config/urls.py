from django.contrib import admin
from django.urls import path

from schedule import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.schedule, name="schedule"),
    path("health/", views.health, name="health"),
]