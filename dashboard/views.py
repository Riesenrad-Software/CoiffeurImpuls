"""Editor dashboard shell and protected placeholder views."""

from __future__ import annotations

from django.http import Http404
from django.views.generic import TemplateView

from dashboard.navigation import DASHBOARD_SECTIONS, SECTIONS_BY_KEY, DashboardSection
from dashboard.permissions import EditorRequiredMixin


class DashboardIndexView(EditorRequiredMixin, TemplateView):
    """Short orientation page linking to the editorial sections."""

    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "active_section": "index",
                "sections": DASHBOARD_SECTIONS,
            }
        )
        return context


class SectionPlaceholderView(EditorRequiredMixin, TemplateView):
    """Protected placeholder route for a section implemented later."""

    template_name = "dashboard/placeholder.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        section = self._get_section()
        context.update({"active_section": section.key, "section": section})
        return context

    def _get_section(self) -> DashboardSection:
        section_key = self.kwargs.get("section")
        section = SECTIONS_BY_KEY.get(section_key)
        if section is None:
            raise Http404("Unbekannter Dashboard-Bereich.")
        return section
