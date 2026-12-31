"""Operator and technical-admin separation tests."""

from __future__ import annotations

from django.test import TestCase
from django.urls import reverse

from tests.support import create_editor, create_superuser


class AdminSeparationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.operator = create_editor("betreiberin")
        cls.technical_admin = create_superuser("technischer-admin")

    def test_operator_is_not_staff_and_has_no_user_management_permissions(self):
        self.assertFalse(self.operator.is_staff)
        self.assertFalse(self.operator.is_superuser)
        self.assertFalse(self.operator.has_perm("auth.add_user"))
        self.assertFalse(self.operator.has_perm("auth.change_user"))
        self.assertFalse(self.operator.has_perm("auth.delete_user"))

    def test_operator_cannot_open_admin_index(self):
        self.client.force_login(self.operator)

        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_operator_cannot_open_user_management_pages(self):
        self.client.force_login(self.operator)

        for url in (
            reverse("admin:auth_user_changelist"),
            reverse("admin:auth_user_change", args=[self.operator.pk]),
            reverse("admin:auth_user_add"),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("admin:login"), response.url)

    def test_operator_cannot_change_user_through_admin_post(self):
        self.client.force_login(self.operator)

        response = self.client.post(
            reverse("admin:auth_user_change", args=[self.operator.pk]),
            {
                "username": self.operator.username,
                "is_staff": "on",
                "date_joined_0": "2026-01-01",
                "date_joined_1": "00:00:00",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)
        self.operator.refresh_from_db()
        self.assertFalse(self.operator.is_staff)

    def test_technical_admin_can_access_admin_and_user_management(self):
        self.client.force_login(self.technical_admin)

        for url in (
            reverse("admin:index"),
            reverse("admin:auth_user_changelist"),
            reverse("admin:auth_user_change", args=[self.operator.pk]),
            reverse("admin:auth_user_add"),
            reverse("admin:auth_user_password_change", args=[self.operator.pk]),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
