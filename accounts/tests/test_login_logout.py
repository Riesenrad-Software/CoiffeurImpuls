"""Login, logout, session and CSRF tests for the editor authentication."""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse

from tests.support import TEST_PASSWORD, create_editor, extract_csrf_token


class LoginViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("redakteurin")

    def test_login_page_renders_german_form_and_noindex(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Benutzername")
        self.assertContains(response, "Passwort")
        self.assertContains(response, "Anmelden")
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'name="robots" content="noindex, nofollow"')
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertNotContains(response, "/admin/")

    def test_authenticated_user_is_redirected_to_dashboard(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("accounts:login"))

        self.assertRedirects(response, reverse("dashboard:index"))

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": self.editor.username, "password": TEST_PASSWORD},
        )

        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_respects_safe_next_parameter(self):
        next_url = reverse("dashboard:willkommen")

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.editor.username,
                "password": TEST_PASSWORD,
                "next": next_url,
            },
        )

        self.assertRedirects(response, next_url)

    def test_login_ignores_external_next_parameter(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.editor.username,
                "password": TEST_PASSWORD,
                "next": "https://example.invalid/phishing",
            },
        )

        self.assertRedirects(response, reverse("dashboard:index"))

    def _invalid_login(self, username: str):
        return self.client.post(
            reverse("accounts:login"),
            {"username": username, "password": "wrong-password"},
        )

    def test_invalid_credentials_use_generic_german_message(self):
        existing = self._invalid_login(self.editor.username)
        unknown = self._invalid_login("unbekannte-person")

        self.assertEqual(existing.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertContains(existing, "Bitte Benutzername und Passwort eingeben.")
        self.assertContains(unknown, "Bitte Benutzername und Passwort eingeben.")
        existing_errors = [
            str(error) for error in existing.context["form"].non_field_errors()
        ]
        unknown_errors = [
            str(error) for error in unknown.context["form"].non_field_errors()
        ]
        self.assertEqual(existing_errors, unknown_errors)

    def test_login_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        page = client.get(reverse("accounts:login"))
        token = extract_csrf_token(page)

        rejected = client.post(
            reverse("accounts:login"),
            {"username": self.editor.username, "password": TEST_PASSWORD},
        )
        self.assertEqual(rejected.status_code, 403)

        accepted = client.post(
            reverse("accounts:login"),
            {
                "username": self.editor.username,
                "password": TEST_PASSWORD,
                "csrfmiddlewaretoken": token,
            },
        )
        self.assertRedirects(accepted, reverse("dashboard:index"))


class LogoutViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("redakteurin")

    def test_logout_post_invalidates_session(self):
        self.client.force_login(self.editor)
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get(reverse("dashboard:index")).status_code, 200)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)
        dashboard_response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(dashboard_response.status_code, 302)
        self.assertTrue(dashboard_response.url.startswith(reverse("accounts:login")))

    def test_logout_get_is_not_allowed(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.editor)
        dashboard = client.get(reverse("dashboard:index"))
        token = extract_csrf_token(dashboard)

        rejected = client.post(reverse("accounts:logout"))
        self.assertEqual(rejected.status_code, 403)
        self.assertIn("_auth_user_id", client.session)

        accepted = client.post(
            reverse("accounts:logout"), {"csrfmiddlewaretoken": token}
        )
        self.assertRedirects(accepted, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", client.session)


class AuthenticationSettingsTests(SimpleTestCase):
    def test_session_settings_use_database_sessions_and_safe_cookies(self):
        self.assertEqual(
            settings.SESSION_ENGINE, "django.contrib.sessions.backends.db"
        )
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, "Lax")
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, "Lax")
        self.assertEqual(settings.SESSION_COOKIE_AGE, 8 * 60 * 60)

    def test_password_validator_requires_twelve_characters(self):
        minimum_length = next(
            validator
            for validator in settings.AUTH_PASSWORD_VALIDATORS
            if validator["NAME"]
            == "django.contrib.auth.password_validation.MinimumLengthValidator"
        )
        self.assertEqual(minimum_length["OPTIONS"]["min_length"], 12)
        with self.assertRaises(ValidationError):
            validate_password("zu-kurz")
        validate_password("genug-zeichen-fuer-das-passwort")
