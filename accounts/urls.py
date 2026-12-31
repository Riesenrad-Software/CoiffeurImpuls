"""URL configuration for login and logout."""

from __future__ import annotations

from django.contrib.auth.views import LogoutView
from django.urls import path

from accounts.views import DashboardLoginView

app_name = "accounts"

urlpatterns = [
    path("anmelden/", DashboardLoginView.as_view(), name="login"),
    path("abmelden/", LogoutView.as_view(), name="logout"),
]
