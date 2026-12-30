"""Test settings with isolated database and private media root."""

from __future__ import annotations

import atexit
import shutil
import tempfile
from pathlib import Path

from config.settings.base import *  # noqa: F401,F403
from config.settings.validation import TEST_INSECURE_SECRET_KEY

SECRET_KEY = TEST_INSECURE_SECRET_KEY
DEBUG = False
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "TEST": {"NAME": ":memory:"},
    }
}

def _test_private_media_root() -> str:
    base_dir = BASE_DIR.resolve()
    candidate = Path(tempfile.gettempdir()).resolve()
    if candidate.is_relative_to(base_dir):
        candidate = Path("/tmp")
    return tempfile.mkdtemp(prefix="coiffeurimpuls-test-media-", dir=candidate)


TEST_PRIVATE_MEDIA_ROOT = _test_private_media_root()
atexit.register(shutil.rmtree, TEST_PRIVATE_MEDIA_ROOT, ignore_errors=True)
PRIVATE_MEDIA_ROOT = Path(TEST_PRIVATE_MEDIA_ROOT)
APP_SOURCE_URL = "https://example.invalid/coiffeurimpuls-source"

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
