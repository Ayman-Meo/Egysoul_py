from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def _role_required(want_pharmacy):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(f"/accounts/login/?next={request.path}")
            if request.user.is_pharmacy != want_pharmacy:
                messages.info(
                    request,
                    "That page is for "
                    f"{'pharmacies' if want_pharmacy else 'suppliers'} only. "
                    "You have been sent to your own dashboard.",
                )
                from django.urls import reverse

                return redirect(reverse(request.user.dashboard_url_name()))
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator


def pharmacy_required(view_func):
    """Only pharmacy accounts may proceed; suppliers go to their dashboard."""
    return _role_required(True)(view_func)


def supplier_required(view_func):
    """Only supplier accounts may proceed; pharmacies go to their dashboard."""
    return _role_required(False)(view_func)
