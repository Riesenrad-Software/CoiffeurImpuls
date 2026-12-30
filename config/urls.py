"""Root URL configuration (WP-01 exposes only the technical Django Admin)."""

from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
