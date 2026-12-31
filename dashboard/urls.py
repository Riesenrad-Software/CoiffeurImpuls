"""URL configuration for the editor dashboard shell."""

from __future__ import annotations

from django.urls import path

from dashboard.navigation import DASHBOARD_SECTIONS
from dashboard.views import DashboardIndexView, SectionPlaceholderView

app_name = "dashboard"

urlpatterns = [
    path("", DashboardIndexView.as_view(), name="index"),
]

for section in DASHBOARD_SECTIONS:
    urlpatterns.append(
        path(
            f"{section.slug}/",
            SectionPlaceholderView.as_view(),
            {"section": section.key},
            name=section.key,
        )
    )
