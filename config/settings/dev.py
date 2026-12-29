"""Local development settings."""

from __future__ import annotations

import os

from config.settings.base import *  # noqa: F401,F403
from config.settings.env import load_env_file, parse_bool, parse_list, resolve_path

load_env_file(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", DEV_INSECURE_SECRET_KEY)
DEBUG = parse_bool(os.environ.get("DJANGO_DEBUG", "true"), "DJANGO_DEBUG")
ALLOWED_HOSTS = parse_list(
    os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
) or ["localhost", "127.0.0.1", "[::1]"]

DATABASE_PATH = resolve_path(
    os.environ.get("DJANGO_DATABASE_PATH", "db.sqlite3"), BASE_DIR
)
PRIVATE_MEDIA_ROOT = resolve_path(
    os.environ.get("DJANGO_PRIVATE_MEDIA_ROOT", "var/private_media"), BASE_DIR
)
STATIC_ROOT = resolve_path(
    os.environ.get("DJANGO_STATIC_ROOT", "staticfiles"), BASE_DIR
)
APP_SOURCE_URL = os.environ.get("DJANGO_APP_SOURCE_URL", "")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATABASE_PATH,
    }
}

SESSION_COOKIE_SECURE = parse_bool(
    os.environ.get("DJANGO_SESSION_COOKIE_SECURE", "false"),
    "DJANGO_SESSION_COOKIE_SECURE",
)
CSRF_COOKIE_SECURE = parse_bool(
    os.environ.get("DJANGO_CSRF_COOKIE_SECURE", "false"),
    "DJANGO_CSRF_COOKIE_SECURE",
)
AXES_ENABLED = parse_bool(
    os.environ.get("DJANGO_AXES_ENABLED", "true"), "DJANGO_AXES_ENABLED"
)
