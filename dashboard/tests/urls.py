"""Test-only URL configuration for message and mutation permission checks."""

from __future__ import annotations

from django.contrib import messages
from django.http import HttpResponse, HttpResponseNotAllowed
from django.shortcuts import render
from django.urls import include, path

from dashboard.permissions import editor_required


@editor_required
def message_demo(request):
    messages.success(
        request, "Gespeichert. Die Änderung ist auf der Website sichtbar."
    )
    messages.error(
        request,
        "Das Bild konnte nicht verarbeitet werden. Das bisherige Bild bleibt erhalten.",
    )
    return render(request, "dashboard/index.html")


@editor_required
def mutation_demo(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    return HttpResponse("gespeichert")


urlpatterns = [
    path("", include("accounts.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("test/messages/", message_demo, name="test_messages"),
    path("test/mutation/", mutation_demo, name="test_mutation"),
]
