"""Baseline django-axes protection for the Django Admin login (WP-01)."""

from __future__ import annotations

from axes.models import AccessAttempt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase


class AdminLoginAxesTests(TestCase):
    admin_login_url = "/admin/login/"

    def _post_login(self, username: str, password: str):
        return self.client.post(
            self.admin_login_url,
            {"username": username, "password": password, "next": "/admin/"},
        )

    def test_repeated_admin_login_failures_lock_the_login(self):
        username = "locked-admin"
        get_user_model().objects.create_superuser(
            username=username,
            email="locked-admin@example.invalid",
            password="correct-password-for-test",
        )

        for _ in range(settings.AXES_FAILURE_LIMIT):
            self._post_login(username, "wrong-password")

        blocked_response = self._post_login(username, "correct-password-for-test")

        self.assertEqual(blocked_response.status_code, 429)
        self.assertTrue(AccessAttempt.objects.filter(username=username).exists())
        self.assertFalse(blocked_response.wsgi_request.user.is_authenticated)
