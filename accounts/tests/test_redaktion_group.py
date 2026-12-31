"""Redaktion group creation and permission assignment tests."""

from __future__ import annotations

from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase

from accounts.roles import (
    PERMISSION_ACTIONS,
    REDAKTION_GROUP_NAME,
    REDAKTION_MODEL_PERMISSIONS,
    required_redaktion_codenames,
)


class RedaktionGroupCommandTests(TestCase):
    def _run_command(self):
        return call_command("ensure_redaktion_group", stdout=StringIO())

    def test_command_creates_group_with_explicit_content_permissions_only(self):
        user_count = get_user_model().objects.count()

        self._run_command()

        group = Group.objects.get(name=REDAKTION_GROUP_NAME)
        self.assertEqual(Group.objects.filter(name=REDAKTION_GROUP_NAME).count(), 1)
        self.assertEqual(get_user_model().objects.count(), user_count)

        permissions = list(
            group.permissions.values_list(
                "content_type__app_label", "codename"
            )
        )
        self.assertEqual(
            {app_label for app_label, _codename in permissions}, {"content"}
        )
        self.assertEqual(
            {codename for _app_label, codename in permissions},
            set(required_redaktion_codenames()),
        )
        self.assertFalse(
            group.permissions.filter(content_type__app_label="auth").exists()
        )

        expected_count = len(REDAKTION_MODEL_PERMISSIONS) * len(PERMISSION_ACTIONS)
        self.assertEqual(len(permissions), expected_count)

    def test_command_is_idempotent_and_preserves_members(self):
        self._run_command()
        group = Group.objects.get(name=REDAKTION_GROUP_NAME)
        member = get_user_model().objects.create_user(
            username="redakteurin", password="correct-password-for-test"
        )
        member.groups.add(group)

        self._run_command()

        self.assertEqual(Group.objects.filter(name=REDAKTION_GROUP_NAME).count(), 1)
        group.refresh_from_db()
        self.assertIn(member, group.user_set.all())
        self.assertEqual(
            set(group.permissions.values_list("codename", flat=True)),
            set(required_redaktion_codenames()),
        )
        self.assertEqual(get_user_model().objects.filter(username="redakteurin").count(), 1)

    def test_group_member_receives_editor_permission_but_no_user_management(self):
        self._run_command()
        group = Group.objects.get(name=REDAKTION_GROUP_NAME)
        member = get_user_model().objects.create_user(
            username="redakteurin", password="correct-password-for-test"
        )
        member.groups.add(group)

        self.assertTrue(member.has_perm("content.change_sectioncontent"))
        self.assertTrue(member.has_perm("content.view_sectioncontent"))
        self.assertFalse(member.has_perm("auth.change_user"))
        self.assertFalse(member.has_perm("auth.add_user"))
        self.assertFalse(member.is_staff)
