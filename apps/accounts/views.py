from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import FormView

from .forms import SignUpForm


def _redirect_to_dashboard(request):
    """The `is_pharmacy` decision from the flowchart, applied after auth."""
    if not request.user.is_pharmacy:
        # A `next` pointing at a pharmacy page would bounce a supplier anyway,
        # so only honour it when it belongs to their own side.
        nxt = request.GET.get("next", "")
        if nxt.startswith("/supplier/"):
            return redirect(nxt)
    else:
        nxt = request.GET.get("next", "")
        if nxt.startswith("/pharmacy/"):
            return redirect(nxt)
    return redirect(reverse(request.user.dashboard_url_name()))


class SignUpView(FormView):
    """sign_up?? -> register, then go straight to the right dashboard."""

    template_name = "accounts/signup.html"
    form_class = SignUpForm

    def get_initial(self):
        initial = super().get_initial()
        role = self.request.GET.get("role", "")
        if role in ("pharmacy", "supplier"):
            initial["role"] = role
        return initial

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(
            self.request,
            f"Welcome to Soul! Your {user.role} account has been created.",
        )
        return _redirect_to_dashboard(self.request)


class SignInView(LoginView):
    """sign_in?? -> authenticate, then branch on is_pharmacy."""

    template_name = "accounts/login.html"

    def get_success_url(self):
        # LoginView calls this; route by role instead of the default URL.
        return reverse(self.request.user.dashboard_url_name())


class SignOutView(LogoutView):
    next_page = "/"
