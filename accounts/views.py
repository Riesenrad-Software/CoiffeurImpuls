"""Login and logout views for the editor dashboard."""

from __future__ import annotations

from django.contrib.auth.views import LoginView

from accounts.forms import DashboardAuthenticationForm


class DashboardLoginView(LoginView):
    """Small LoginView subclass using Django Auth and Axes protection."""

    authentication_form = DashboardAuthenticationForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True
