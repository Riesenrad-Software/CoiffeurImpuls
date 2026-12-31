"""Dashboard shell, permission matrix, messages, noindex and CSRF tests."""

from __future__ import annotations

import re

from django.test import Client, TestCase, override_settings
from django.urls import reverse

from dashboard.navigation import DASHBOARD_SECTIONS
from tests.support import (
    create_editor,
    create_superuser,
    create_user,
    extract_csrf_token,
)


class DashboardShellAuthzTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("redakteurin")
        cls.authenticated_non_editor = create_user("nur-angemeldet")
        cls.technical_admin = create_superuser("technischer-admin")

    def _dashboard_urls(self):
        return [reverse("dashboard:index")] + [
            reverse(f"dashboard:{section.key}") for section in DASHBOARD_SECTIONS
        ]

    def test_anonymous_get_redirects_to_login_without_dashboard_content(self):
        for url in self._dashboard_urls():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(reverse("accounts:login")))
                self.assertIn("next=", response.url)
                self.assertNotContains(response, "Abmelden", status_code=302)

    def test_anonymous_post_to_protected_route_redirects_to_login(self):
        url = reverse("dashboard:willkommen")

        response = self.client.post(url, {"value": "unbefugt"})

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("accounts:login")))

    def test_authenticated_non_editor_gets_403(self):
        self.client.force_login(self.authenticated_non_editor)

        for url in self._dashboard_urls():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403)

    def test_authenticated_non_editor_post_gets_403(self):
        self.client.force_login(self.authenticated_non_editor)

        response = self.client.post(reverse("dashboard:willkommen"))

        self.assertEqual(response.status_code, 403)

    def test_editor_can_access_shell_and_all_protected_placeholders(self):
        self.client.force_login(self.editor)

        for url in self._dashboard_urls():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Abmelden")
                self.assertNotContains(response, "/admin/")

        for section in DASHBOARD_SECTIONS:
            with self.subTest(section=section.key):
                response = self.client.get(reverse(f"dashboard:{section.key}"))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, section.label.replace("&", "&amp;"))
                self.assertContains(response, "bereitgestellt")

    def test_technical_admin_can_access_dashboard_shell(self):
        self.client.force_login(self.technical_admin)

        for url in self._dashboard_urls():
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_dashboard_renders_german_navigation_labels_and_active_section(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("dashboard:willkommen"))

        self.assertEqual(response.status_code, 200)
        for label in (
            "Willkommen",
            "Mitteilungen",
            "Hier &amp; Jetzt",
            "Impulse",
            "Wann &amp; Wo",
            "Kontakt und Titelbild",
            "Impressum und Datenschutz",
        ):
            self.assertContains(response, label)
        self.assertContains(response, "Redaktionsnavigation")
        self.assertRegex(
            response.content.decode("utf-8"),
            re.compile(
                r'<a[^>]+href="/dashboard/willkommen/"[^>]*aria-current="page"'
            ),
        )

    def test_dashboard_index_links_to_every_section(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        for section in DASHBOARD_SECTIONS:
            self.assertContains(response, f'href="{reverse(f"dashboard:{section.key}")}"')

    def test_dashboard_has_noindex_headers_and_no_store_cache(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertContains(
            response, '<meta name="robots" content="noindex, nofollow">', html=True
        )


@override_settings(ROOT_URLCONF="dashboard.tests.urls")
class DashboardMessageRenderingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("redakteurin")

    def test_success_and_error_messages_are_rendered_in_german(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("test_messages"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, "Gespeichert. Die Änderung ist auf der Website sichtbar."
        )
        self.assertContains(
            response,
            "Das Bild konnte nicht verarbeitet werden. Das bisherige Bild bleibt erhalten.",
        )
        self.assertContains(response, 'role="status"')
        self.assertContains(response, 'role="alert"')


@override_settings(ROOT_URLCONF="dashboard.tests.urls")
class DashboardMutationAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.editor = create_editor("redakteurin")
        cls.authenticated_non_editor = create_user("nur-angemeldet")

    def test_anonymous_post_redirects_to_login(self):
        response = self.client.post(reverse("test_mutation"))

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("accounts:login")))

    def test_authenticated_non_editor_post_gets_403(self):
        self.client.force_login(self.authenticated_non_editor)

        response = self.client.post(reverse("test_mutation"))

        self.assertEqual(response.status_code, 403)

    def test_editor_post_is_allowed(self):
        self.client.force_login(self.editor)

        response = self.client.post(reverse("test_mutation"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "gespeichert")

    def test_editor_get_on_mutation_endpoint_is_not_allowed(self):
        self.client.force_login(self.editor)

        response = self.client.get(reverse("test_mutation"))

        self.assertEqual(response.status_code, 405)

    def test_mutation_rejects_post_without_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.editor)
        dashboard = client.get(reverse("dashboard:index"))
        token = extract_csrf_token(dashboard)

        rejected = client.post(reverse("test_mutation"))
        self.assertEqual(rejected.status_code, 403)

        accepted = client.post(
            reverse("test_mutation"), {"csrfmiddlewaretoken": token}
        )
        self.assertEqual(accepted.status_code, 200)

    def test_csrf_protected_mutation_still_requires_editor_permission(self):
        client = Client(enforce_csrf_checks=True)
        login_page = client.get(reverse("accounts:login"))
        token = extract_csrf_token(login_page)
        client.force_login(self.authenticated_non_editor)

        response = client.post(
            reverse("test_mutation"), {"csrfmiddlewaretoken": token}
        )

        self.assertEqual(response.status_code, 403)
