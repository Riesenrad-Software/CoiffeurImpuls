"""Role definitions for the editorial group."""

from __future__ import annotations

REDAKTION_GROUP_NAME = "Redaktion"

# Explicit editorial model permissions; no Django Auth user-management
# permissions are granted. Later work packages extend this list when they add
# editorial models.
REDAKTION_MODEL_PERMISSIONS: tuple[tuple[str, str], ...] = (
    ("content", "sitesettings"),
    ("content", "sectioncontent"),
    ("content", "legalpage"),
    ("content", "announcement"),
)

PERMISSION_ACTIONS: tuple[str, ...] = ("view", "add", "change", "delete")


def required_redaktion_codenames() -> tuple[str, ...]:
    """Return the explicit permission codenames expected for the group."""
    return tuple(
        f"{action}_{model_name}"
        for _app_label, model_name in REDAKTION_MODEL_PERMISSIONS
        for action in PERMISSION_ACTIONS
    )
