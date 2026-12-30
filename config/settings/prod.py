"""Production settings with fail-closed validation."""

from __future__ import annotations

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from config.settings.base import *  # noqa: F401,F403
from config.settings.env import parse_bool, parse_list, resolve_path
from config.settings.validation import validate_production_config


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Required environment variable {name} is missing or empty.")
    return value


def _required_bool(name: str) -> bool:
    return parse_bool(_required_env(name), name)


def _required_list(name: str) -> list[str]:
    return parse_list(_required_env(name))


SECRET_KEY = _required_env("DJANGO_SECRET_KEY")
DEBUG = _required_bool("DJANGO_DEBUG")
ALLOWED_HOSTS = _required_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = parse_list(os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", ""))

DATABASE_PATH = _required_env("DJANGO_DATABASE_PATH")
PRIVATE_MEDIA_ROOT = _required_env("DJANGO_PRIVATE_MEDIA_ROOT")
STATIC_ROOT = resolve_path(
    os.environ.get("DJANGO_STATIC_ROOT", "staticfiles"), BASE_DIR
)
APP_SOURCE_URL = _required_env("DJANGO_APP_SOURCE_URL")

SESSION_COOKIE_SECURE = _required_bool("DJANGO_SESSION_COOKIE_SECURE")
CSRF_COOKIE_SECURE = _required_bool("DJANGO_CSRF_COOKIE_SECURE")
AXES_ENABLED = _required_bool("DJANGO_AXES_ENABLED")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATABASE_PATH,
    }
}

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = None
if parse_bool(
    os.environ.get("DJANGO_TRUST_X_FORWARDED_PROTO", "false"),
    "DJANGO_TRUST_X_FORWARDED_PROTO",
):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HSTS is intentionally left unset in WP-01 until HTTPS is confirmed for the
# deployment host; WP-13 performs final production hardening.
SECURE_HSTS_SECONDS = 0

validate_production_config(
    {
        "secret_key": SECRET_KEY,
        "debug": DEBUG,
        "allowed_hosts": ALLOWED_HOSTS,
        "csrf_trusted_origins": CSRF_TRUSTED_ORIGINS,
        "database_path": DATABASE_PATH,
        "private_media_root": str(PRIVATE_MEDIA_ROOT),
        "static_root": str(STATIC_ROOT),
        "base_dir": BASE_DIR,
        "app_source_url": APP_SOURCE_URL,
        "session_cookie_secure": SESSION_COOKIE_SECURE,
        "csrf_cookie_secure": CSRF_COOKIE_SECURE,
        "session_cookie_httponly": SESSION_COOKIE_HTTPONLY,
        "axes_enabled": AXES_ENABLED,
        "axes_installed": "axes" in INSTALLED_APPS,
        "axes_middleware": "axes.middleware.AxesMiddleware" in MIDDLEWARE,
        "axes_backend": "axes.backends.AxesStandaloneBackend" in AUTHENTICATION_BACKENDS,
    }
)

PRIVATE_MEDIA_ROOT = Path(PRIVATE_MEDIA_ROOT)
