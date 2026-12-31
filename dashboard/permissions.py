"""Shared editor permission checks for dashboard views."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps

from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import HttpRequest, HttpResponse

from dashboard.navigation import DASHBOARD_SECTIONS

EDITOR_PERMISSION = "content.change_sectioncontent"


class EditorRequiredMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Require an authenticated user with the shared editorial permission."""

    permission_required = EDITOR_PERMISSION

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("nav_items", DASHBOARD_SECTIONS)
        return context


def editor_required(view_func: Callable) -> Callable:
    """Function-view equivalent of :class:`EditorRequiredMixin`."""

    @wraps(view_func)
    @login_required
    @permission_required(EDITOR_PERMISSION, raise_exception=True)
    def wrapped(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        return view_func(request, *args, **kwargs)

    return wrapped
