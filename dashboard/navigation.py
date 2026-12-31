"""Fixed German navigation model for the editor dashboard."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DashboardSection:
    key: str
    slug: str
    label: str

    @property
    def route_name(self) -> str:
        return f"dashboard:{self.key}"


DASHBOARD_SECTIONS: tuple[DashboardSection, ...] = (
    DashboardSection("willkommen", "willkommen", "Willkommen"),
    DashboardSection("mitteilungen", "mitteilungen", "Mitteilungen"),
    DashboardSection("hier_jetzt", "hier-jetzt", "Hier & Jetzt"),
    DashboardSection("impulse", "impulse", "Impulse"),
    DashboardSection("wann_wo", "wann-wo", "Wann & Wo"),
    DashboardSection("kontakt", "kontakt", "Kontakt und Titelbild"),
    DashboardSection("rechtliches", "rechtliches", "Impressum und Datenschutz"),
)

SECTIONS_BY_KEY = {section.key: section for section in DASHBOARD_SECTIONS}
