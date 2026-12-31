"""Response headers for private authentication and dashboard areas."""

from __future__ import annotations

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

_PRIVATE_PATH_PREFIXES = ("/dashboard/", "/anmelden/", "/abmelden/")


class PrivateAreaHeadersMiddleware:
    """Mark private areas as non-indexable and uncached."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        if request.path.startswith(_PRIVATE_PATH_PREFIXES):
            response["X-Robots-Tag"] = "noindex, nofollow"
            if request.path.startswith("/dashboard/"):
                response["Cache-Control"] = "no-store"
        return response
