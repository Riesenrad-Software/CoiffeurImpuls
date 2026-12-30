"""Production settings fail-closed validation tests (WP-01)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from config.settings.validation import (
    DEV_INSECURE_SECRET_KEY,
    TEST_INSECURE_SECRET_KEY,
    validate_production_config,
)


class ProductionValidationTests(SimpleTestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(dir="/tmp")
        self.addCleanup(self._tmp.cleanup)
        self.tmp_path = Path(self._tmp.name)
        self.private_media = self.tmp_path / "private_media"
        self.private_media.mkdir()
        self.static_root = self.tmp_path / "staticfiles"
        self.static_root.mkdir()
        self.not_a_directory = self.tmp_path / "not_a_directory"
        self.not_a_directory.write_text("not a directory", encoding="utf-8")
        self.valid_config = {
            "secret_key": "v3ry-s3cur3-" + "x" * 64,
            "debug": False,
            "allowed_hosts": ["example.com"],
            "csrf_trusted_origins": ["https://example.com"],
            "database_path": str(self.tmp_path / "db.sqlite3"),
            "private_media_root": str(self.private_media),
            "static_root": str(self.static_root),
            "base_dir": str(settings.BASE_DIR),
            "app_source_url": "https://example.com/source",
            "session_cookie_secure": True,
            "csrf_cookie_secure": True,
            "session_cookie_httponly": True,
            "axes_enabled": True,
            "axes_installed": True,
            "axes_middleware": True,
            "axes_backend": True,
        }

    def assert_invalid(self, **overrides):
        config = dict(self.valid_config)
        config.update(overrides)
        with self.assertRaises(ImproperlyConfigured):
            validate_production_config(config)

    def test_valid_production_configuration_passes(self):
        validate_production_config(self.valid_config)

    def test_secret_key_must_be_present_non_placeholder_and_long_enough(self):
        for invalid in ("", "   ", None, "change-me", "a" * 20):
            with self.subTest(secret_key=invalid):
                self.assert_invalid(secret_key=invalid)
        for insecure_key in (DEV_INSECURE_SECRET_KEY, TEST_INSECURE_SECRET_KEY):
            with self.subTest(secret_key=insecure_key):
                self.assert_invalid(secret_key=insecure_key)

    def test_debug_must_be_false(self):
        for invalid in (True, None, "False"):
            with self.subTest(debug=invalid):
                self.assert_invalid(debug=invalid)

    def test_allowed_hosts_must_be_explicit_and_non_empty(self):
        for invalid in ([], ["*"], [""], ["example.com", "*"]):
            with self.subTest(allowed_hosts=invalid):
                self.assert_invalid(allowed_hosts=invalid)

    def test_csrf_trusted_origins_must_be_https_origins(self):
        for invalid in (["http://example.com"], ["not-a-url"], [""]):
            with self.subTest(csrf_trusted_origins=invalid):
                self.assert_invalid(csrf_trusted_origins=invalid)

    def test_database_path_must_be_absolute_and_writable(self):
        self.assert_invalid(database_path="")
        self.assert_invalid(database_path="db.sqlite3")
        self.assert_invalid(database_path=str(self.tmp_path / "missing" / "db.sqlite3"))

    def test_private_media_root_must_exist_be_absolute_and_writable(self):
        self.assert_invalid(private_media_root="")
        self.assert_invalid(private_media_root="private_media")
        self.assert_invalid(private_media_root=str(self.tmp_path / "missing"))
        self.assert_invalid(private_media_root=str(self.not_a_directory))
        self.assert_invalid(private_media_root=str(self.private_media), base_dir=str(self.tmp_path))

    def test_private_media_and_static_roots_must_not_overlap(self):
        private_inside_static = self.static_root / "private"
        static_inside_private = self.private_media / "static"
        private_inside_static.mkdir()
        static_inside_private.mkdir()

        self.assert_invalid(private_media_root=str(private_inside_static))
        self.assert_invalid(static_root=str(static_inside_private))

    def test_source_url_must_be_https(self):
        for invalid in ("", "http://example.com/source", "not-a-url"):
            with self.subTest(app_source_url=invalid):
                self.assert_invalid(app_source_url=invalid)

    def test_secure_cookie_flags_must_be_true(self):
        self.assert_invalid(session_cookie_secure=False)
        self.assert_invalid(csrf_cookie_secure=False)
        self.assert_invalid(session_cookie_httponly=False)

    def test_axes_must_be_enabled_and_fully_configured(self):
        for key in (
            "axes_enabled",
            "axes_installed",
            "axes_middleware",
            "axes_backend",
        ):
            with self.subTest(key=key):
                self.assert_invalid(**{key: False})


class ProductionModuleImportTests(SimpleTestCase):
    def _import_prod(self, extra_env):
        env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(settings.BASE_DIR),
        }
        env.update(extra_env)
        return subprocess.run(
            [sys.executable, "-c", "import config.settings.prod"],
            cwd=settings.BASE_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_production_module_fails_closed_without_environment(self):
        result = self._import_prod({})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ImproperlyConfigured", result.stderr)

    def test_production_module_imports_with_complete_safe_environment(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
            tmp_path = Path(tmp)
            private_media = tmp_path / "private_media"
            private_media.mkdir()
            result = self._import_prod(
                {
                    "DJANGO_SECRET_KEY": "v3ry-s3cur3-" + "x" * 64,
                    "DJANGO_DEBUG": "false",
                    "DJANGO_ALLOWED_HOSTS": "example.com",
                    "DJANGO_DATABASE_PATH": str(tmp_path / "db.sqlite3"),
                    "DJANGO_PRIVATE_MEDIA_ROOT": str(private_media),
                    "DJANGO_STATIC_ROOT": str(tmp_path / "staticfiles"),
                    "DJANGO_APP_SOURCE_URL": "https://example.com/source",
                    "DJANGO_SESSION_COOKIE_SECURE": "true",
                    "DJANGO_CSRF_COOKIE_SECURE": "true",
                    "DJANGO_AXES_ENABLED": "true",
                }
            )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
