"""Baseline smoke and test-environment isolation tests (WP-01)."""

from __future__ import annotations

from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.test import SimpleTestCase


class BaseTemplateSmokeTests(SimpleTestCase):
    def test_base_template_renders_skip_link_and_local_css(self):
        html = render_to_string("base.html")

        self.assertIn('lang="de"', html)
        self.assertIn('href="#main-content"', html)
        self.assertIn("Zum Inhalt springen", html)
        self.assertIn('href="/static/css/app.css"', html)
        self.assertNotIn("cdn.", html.lower())


class TestSettingsIsolationTests(SimpleTestCase):
    def test_test_database_uses_in_memory_sqlite(self):
        self.assertEqual(settings.DATABASES["default"]["TEST"]["NAME"], ":memory:")

    def test_private_media_root_is_a_temporary_directory_outside_repository(self):
        private_root = Path(settings.PRIVATE_MEDIA_ROOT).resolve()
        repository_root = Path(settings.BASE_DIR).resolve()

        self.assertTrue(private_root.is_dir())
        self.assertTrue(private_root.name.startswith("coiffeurimpuls-test-media-"))
        self.assertFalse(private_root.is_relative_to(repository_root))
