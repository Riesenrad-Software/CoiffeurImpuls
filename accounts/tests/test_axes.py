"""django-axes configuration, lockout, cooldown, reset and client-IP tests."""

from __future__ import annotations

from datetime import timedelta
from io import StringIO

from axes.helpers import (
    IPWARE_INSTALLED,
    get_client_ip_address,
    get_client_parameters,
    get_lockout_parameters,
)
from axes.models import AccessAttempt, AccessFailureLog, AccessLog
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from tests.support import (
    TEST_PASSWORD,
    create_editor,
    create_superuser,
)


class AxesSettingsTests(SimpleTestCase):
    def test_pinned_lockout_configuration(self):
        self.assertTrue(settings.AXES_ENABLED)
        self.assertEqual(settings.AXES_FAILURE_LIMIT, 5)
        self.assertEqual(settings.AXES_COOLOFF_TIME, timedelta(hours=1))
        self.assertTrue(settings.AXES_RESET_ON_SUCCESS)
        self.assertEqual(
            settings.AXES_LOCKOUT_PARAMETERS, [["username", "ip_address"]]
        )
        self.assertTrue(settings.AXES_DISABLE_ACCESS_LOG)
        self.assertFalse(settings.AXES_ENABLE_ACCESS_FAILURE_LOG)
        self.assertEqual(settings.AXES_HTTP_RESPONSE_CODE, 429)
        self.assertEqual(
            settings.AXES_COOLOFF_MESSAGE,
            "Zu viele fehlgeschlagene Anmeldeversuche. Bitte versuchen Sie es später erneut.",
        )
        self.assertEqual(
            settings.AXES_LOCKOUT_TEMPLATE, "accounts/locked_out.html"
        )
        self.assertEqual(
            settings.AXES_HANDLER,
            "axes.handlers.database.AxesDatabaseHandler",
        )
        self.assertIsNone(settings.AXES_CLIENT_IP_CALLABLE)

    def test_lockout_parameter_syntax_is_supported_by_pinned_release(self):
        self.assertEqual(
            get_lockout_parameters(None, {}), [["username", "ip_address"]]
        )
        self.assertEqual(
            get_client_parameters(
                "redakteurin",
                "203.0.113.5",
                "test-agent",
                None,
                {},
            ),
            [{"username": "redakteurin", "ip_address": "203.0.113.5"}],
        )

    def test_lockout_template_uses_the_configured_generic_message(self):
        html = render_to_string("accounts/locked_out.html")

        self.assertIn(settings.AXES_COOLOFF_MESSAGE, html)
        self.assertIn('name="robots" content="noindex, nofollow"', html)
        self.assertNotIn("Minuten", html)
        self.assertNotIn("Stunde", html)


class AxesClientIPUnitTests(SimpleTestCase):
    def test_django_ipware_is_not_installed(self):
        self.assertFalse(IPWARE_INSTALLED)

    def test_remote_addr_is_used_and_forwarded_headers_are_ignored(self):
        request = RequestFactory().post(
            "/anmelden/",
            {"username": "redakteurin", "password": "wrong-password"},
            REMOTE_ADDR="203.0.113.5",
            HTTP_X_FORWARDED_FOR="198.51.100.10, 203.0.113.5",
            HTTP_X_REAL_IP="198.51.100.11",
        )

        self.assertEqual(get_client_ip_address(request), "203.0.113.5")


class AxesDatabaseMigrationTests(TestCase):
    def test_axes_migrations_are_applied_by_migrate(self):
        executor = MigrationExecutor(connection)

        applied_apps = {
            app_label for app_label, _migration_name in executor.loader.applied_migrations
        }
        self.assertIn("axes", applied_apps)
        self.assertEqual(AccessAttempt.objects.count(), 0)


class DashboardLoginAxesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("gesperrte-redakteurin")

    def _post_login(self, username: str, password: str, **extra):
        return self.client.post(
            reverse("accounts:login"),
            {"username": username, "password": password},
            **extra,
        )

    def _fail_login(self, times: int = 5, **extra):
        response = None
        for _ in range(times):
            response = self._post_login(
                self.editor.username, "wrong-password", **extra
            )
        return response

    def test_five_failures_lock_dashboard_login_with_generic_message(self):
        self._fail_login()

        blocked = self._post_login(self.editor.username, TEST_PASSWORD)

        self.assertEqual(blocked.status_code, 429)
        self.assertContains(blocked, settings.AXES_COOLOFF_MESSAGE, status_code=429)
        self.assertNotContains(blocked, self.editor.username, status_code=429)
        self.assertNotContains(blocked, "Minuten", status_code=429)
        self.assertNotContains(blocked, "Stunde", status_code=429)
        self.assertEqual(blocked["X-Robots-Tag"], "noindex, nofollow")
        self.assertFalse(blocked.wsgi_request.user.is_authenticated)
        attempt = AccessAttempt.objects.get(username=self.editor.username)
        self.assertGreaterEqual(attempt.failures_since_start, 5)

    def test_successful_login_after_fewer_failures_resets_attempt_history(self):
        self._fail_login(times=settings.AXES_FAILURE_LIMIT - 1)
        self.assertTrue(
            AccessAttempt.objects.filter(username=self.editor.username).exists()
        )

        response = self._post_login(self.editor.username, TEST_PASSWORD)

        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertFalse(
            AccessAttempt.objects.filter(username=self.editor.username).exists()
        )

    def test_cooldown_expiry_restores_access(self):
        self._fail_login()
        self.assertEqual(
            self._post_login(self.editor.username, TEST_PASSWORD).status_code, 429
        )
        expired_time = (
            timezone.now()
            - settings.AXES_COOLOFF_TIME
            - timedelta(minutes=1)
        )
        AccessAttempt.objects.filter(username=self.editor.username).update(
            attempt_time=expired_time
        )

        response = self._post_login(self.editor.username, TEST_PASSWORD)

        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertFalse(
            AccessAttempt.objects.filter(username=self.editor.username).exists()
        )

    def test_axes_reset_ip_username_command_restores_access(self):
        self._fail_login()
        self.assertEqual(
            self._post_login(self.editor.username, TEST_PASSWORD).status_code, 429
        )

        call_command(
            "axes_reset_ip_username",
            "127.0.0.1",
            self.editor.username,
            stdout=StringIO(),
        )

        self.assertFalse(
            AccessAttempt.objects.filter(username=self.editor.username).exists()
        )
        response = self._post_login(self.editor.username, TEST_PASSWORD)
        self.assertRedirects(response, reverse("dashboard:index"))

    def test_axes_reset_command_restores_access(self):
        self._fail_login()
        self.assertEqual(
            self._post_login(self.editor.username, TEST_PASSWORD).status_code, 429
        )

        call_command("axes_reset", stdout=StringIO())

        self.assertFalse(AccessAttempt.objects.exists())
        response = self._post_login(self.editor.username, TEST_PASSWORD)
        self.assertRedirects(response, reverse("dashboard:index"))

    def test_lockout_response_is_identical_for_known_and_unknown_usernames(self):
        known_client = self.client_class()
        unknown_client = self.client_class()
        for _ in range(settings.AXES_FAILURE_LIMIT):
            known_client.post(
                reverse("accounts:login"),
                {"username": self.editor.username, "password": "wrong-password"},
            )
            unknown_client.post(
                reverse("accounts:login"),
                {"username": "unbekannte-person", "password": "wrong-password"},
            )

        known = known_client.post(
            reverse("accounts:login"),
            {"username": self.editor.username, "password": TEST_PASSWORD},
        )
        unknown = unknown_client.post(
            reverse("accounts:login"),
            {"username": "unbekannte-person", "password": "wrong-password"},
        )

        self.assertEqual(known.status_code, 429)
        self.assertEqual(unknown.status_code, 429)
        self.assertEqual(known.content, unknown.content)
        self.assertNotContains(known, self.editor.username, status_code=429)
        self.assertNotContains(known, "unbekannte-person", status_code=429)

    def test_access_log_is_disabled_after_successful_login(self):
        response = self._post_login(self.editor.username, TEST_PASSWORD)

        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertEqual(AccessLog.objects.count(), 0)

    def test_access_failure_log_is_disabled_and_access_attempt_is_retained(self):
        self._post_login(self.editor.username, "wrong-password")

        self.assertEqual(AccessFailureLog.objects.count(), 0)
        attempt = AccessAttempt.objects.get(username=self.editor.username)
        self.assertEqual(attempt.failures_since_start, 1)
        self.assertIn("password=********************", attempt.post_data)

    def test_spoofed_forwarded_header_does_not_bypass_lockout(self):
        self._fail_login(
            REMOTE_ADDR="127.0.0.1",
            HTTP_X_FORWARDED_FOR="198.51.100.10",
        )

        blocked = self._post_login(
            self.editor.username,
            TEST_PASSWORD,
            REMOTE_ADDR="127.0.0.1",
            HTTP_X_FORWARDED_FOR="203.0.113.99",
        )

        self.assertEqual(blocked.status_code, 429)
        self.assertTrue(
            AccessAttempt.objects.filter(
                username=self.editor.username, ip_address="127.0.0.1"
            ).exists()
        )
        self.assertFalse(
            AccessAttempt.objects.filter(ip_address="203.0.113.99").exists()
        )

    def test_lockout_key_is_combined_username_and_ip(self):
        self._fail_login(REMOTE_ADDR="127.0.0.1")
        self.assertEqual(
            self._post_login(
                self.editor.username,
                TEST_PASSWORD,
                REMOTE_ADDR="127.0.0.1",
            ).status_code,
            429,
        )

        other_ip_response = self._post_login(
            self.editor.username,
            TEST_PASSWORD,
            REMOTE_ADDR="10.0.0.5",
        )

        self.assertRedirects(other_ip_response, reverse("dashboard:index"))
        self.assertTrue(
            AccessAttempt.objects.filter(
                username=self.editor.username, ip_address="127.0.0.1"
            ).exists()
        )


class AdminLoginAxesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = create_superuser("geteilter-admin")

    def _post_login(self, url: str, username: str, password: str, **extra):
        return self.client.post(
            url,
            {"username": username, "password": password, "next": "/admin/"},
            **extra,
        )

    def _fail_login(self, url: str, username: str, **extra):
        for _ in range(settings.AXES_FAILURE_LIMIT):
            self._post_login(url, username, "wrong-password", **extra)

    def test_five_failures_lock_admin_login_with_generic_message(self):
        self._fail_login(reverse("admin:login"), self.admin.username)

        blocked = self._post_login(
            reverse("admin:login"), self.admin.username, TEST_PASSWORD
        )

        self.assertEqual(blocked.status_code, 429)
        self.assertContains(blocked, settings.AXES_COOLOFF_MESSAGE, status_code=429)
        self.assertNotContains(blocked, self.admin.username, status_code=429)
        self.assertFalse(blocked.wsgi_request.user.is_authenticated)

    def test_admin_lockout_blocks_dashboard_login_for_same_username_and_ip(self):
        self._fail_login(reverse("admin:login"), self.admin.username)

        blocked = self._post_login(
            reverse("accounts:login"), self.admin.username, TEST_PASSWORD
        )

        self.assertEqual(blocked.status_code, 429)
        self.assertContains(blocked, settings.AXES_COOLOFF_MESSAGE, status_code=429)

    def test_dashboard_lockout_blocks_admin_login_for_same_username_and_ip(self):
        self._fail_login(reverse("accounts:login"), self.admin.username)

        blocked = self._post_login(
            reverse("admin:login"), self.admin.username, TEST_PASSWORD
        )

        self.assertEqual(blocked.status_code, 429)
        self.assertContains(blocked, settings.AXES_COOLOFF_MESSAGE, status_code=429)
