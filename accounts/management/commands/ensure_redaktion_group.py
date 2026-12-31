"""Create or update the editorial group without creating any users."""

from __future__ import annotations

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError

from accounts.roles import (
    PERMISSION_ACTIONS,
    REDAKTION_GROUP_NAME,
    REDAKTION_MODEL_PERMISSIONS,
)


class Command(BaseCommand):
    help = (
        "Create or update the Redaktion group with explicit editorial model "
        "permissions. No users are created."
    )

    def handle(self, *args, **options) -> None:
        group, created = Group.objects.get_or_create(name=REDAKTION_GROUP_NAME)
        permissions = self._required_permissions()
        group.permissions.add(*permissions)

        status = "Created" if created else "Updated"
        self.stdout.write(
            f"{status} group '{REDAKTION_GROUP_NAME}' with "
            f"{len(permissions)} permissions."
        )

    def _required_permissions(self) -> list[Permission]:
        permissions = []
        missing = []
        for app_label, model_name in REDAKTION_MODEL_PERMISSIONS:
            for action in PERMISSION_ACTIONS:
                codename = f"{action}_{model_name}"
                try:
                    permissions.append(
                        Permission.objects.get(
                            content_type__app_label=app_label,
                            codename=codename,
                        )
                    )
                except Permission.DoesNotExist:
                    missing.append(f"{app_label}.{codename}")
        if missing:
            raise CommandError(
                "Missing expected editorial permissions: " + ", ".join(missing)
            )
        return permissions
