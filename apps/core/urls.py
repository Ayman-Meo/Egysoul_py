from django.urls import path

from .views import dashboard_redirect, health, landing

app_name = "core"

urlpatterns = [
    path("", landing, name="landing"),
    path("dashboard/", dashboard_redirect, name="dashboard"),
    # Health check: register with and without trailing slash so
    # platforms polling bare /health get a direct 200 (no redirect).
    path("health", health),
    path("health/", health, name="health"),
]
