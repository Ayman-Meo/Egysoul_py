from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse


def landing(request):
    """start -> land page. Signed-in users skip straight to their dashboard."""
    if request.user.is_authenticated:
        return redirect(reverse(request.user.dashboard_url_name()))
    return render(request, "core/landing.html")


def health(request):
    """Health check for hosting platforms / uptime monitors.

    Unauthenticated by design. Verifies database connectivity so a
    broken DB reports 503 instead of a false "ok".
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        response = JsonResponse({"status": "error", "database": "unavailable"}, status=503)
    else:
        response = JsonResponse({"status": "ok", "database": "ok"})
    response["Cache-Control"] = "no-store"
    return response


@login_required
def dashboard_redirect(request):
    """Generic /dashboard/ entry point that branches on is_pharmacy."""
    return redirect(reverse(request.user.dashboard_url_name()))
