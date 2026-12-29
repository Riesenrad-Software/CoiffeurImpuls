"""Production settings validation.

This module stays importable without configured Django settings so it can be
unit-tested directly. Production settings call it during module import and
refuse to start when required values are missing or insecure.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlparse

from django.core.exceptions import ImproperlyConfigured

DEV_INSECURE_SECRET_KEY = "django-insecure-coiffeurimpuls-dev-only-do-not-use-in-production"
TEST_INSECURE_SECRET_KEY = "django-insecure-coiffeurimpuls-test-only-do-not-use-in-production"

_MIN_SECRET_KEY_LENGTH = 50
_PLACEHOLDER_MARKERS = (
    "change-me",
    "changeme",
    "replace-me",
    "replace-with",
    "placeholder",
    "example",
    "django-insecure",
    "development-only",
    "test-only",
)


def _secret_key_problem(secret_key: object) -> str | None:
    if not isinstance(secret_key, str) or not secret_key.strip():
        return "SECRET_KEY is missing or empty"
    if secret_key in {DEV_INSECURE_SECRET_KEY, TEST_INSECURE_SECRET_KEY}:
        return "SECRET_KEY must not use the development or test key"
    lowered = secret_key.lower()
    if any(marker in lowered for marker in _PLACEHOLDER_MARKERS):
        return "SECRET_KEY looks like a placeholder value"
    if len(secret_key) < _MIN_SECRET_KEY_LENGTH:
        return f"SECRET_KEY must be at least {_MIN_SECRET_KEY_LENGTH} characters"
    return None


def _required_absolute_path_problem(
    raw_path: object,
    label: str,
    *,
    expect_directory: bool,
    must_exist: bool = True,
) -> tuple[str | None, Path | None]:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return f"{label} is missing", None
    path = Path(raw_path)
    if not path.is_absolute():
        return f"{label} must be an absolute path", None
    resolved = path.resolve()
    if expect_directory:
        if resolved.exists():
            if not resolved.is_dir():
                return f"{label} must be a directory", resolved
            if not os.access(resolved, os.W_OK):
                return f"{label} directory is not writable", resolved
            return None, resolved
        if must_exist:
            return f"{label} directory does not exist", resolved
        parent = resolved.parent
        if not parent.is_dir():
            return f"{label} parent directory does not exist", resolved
        if not os.access(parent, os.W_OK):
            return f"{label} parent directory is not writable", resolved
        return None, resolved
    if resolved.exists():
        if resolved.is_dir():
            return f"{label} must be a file path, not a directory", resolved
        if not os.access(resolved, os.W_OK):
            return f"{label} file is not writable", resolved
        if not os.access(resolved.parent, os.W_OK):
            return f"{label} parent directory is not writable", resolved
        return None, resolved
    parent = resolved.parent
    if not parent.is_dir():
        return f"{label} parent directory does not exist", resolved
    if not os.access(parent, os.W_OK):
        return f"{label} parent directory is not writable", resolved
    return None, resolved


def _source_url_problem(raw_url: object) -> str | None:
    if not isinstance(raw_url, str) or not raw_url.strip():
        return "APP_SOURCE_URL is missing"
    parsed = urlparse(raw_url.strip())
    if parsed.scheme != "https" or not parsed.netloc:
        return "APP_SOURCE_URL must be an absolute https:// URL"
    return None


def _allowed_hosts_problem(allowed_hosts: object) -> str | None:
    if not isinstance(allowed_hosts, (list, tuple)) or not allowed_hosts:
        return "ALLOWED_HOSTS must contain at least one explicit host"
    for host in allowed_hosts:
        if not isinstance(host, str) or not host.strip():
            return "ALLOWED_HOSTS must not contain empty entries"
        if "*" in host:
            return "ALLOWED_HOSTS must not contain wildcard entries"
    return None


def _csrf_origins_problem(origins: object) -> str | None:
    if not isinstance(origins, (list, tuple)):
        return "CSRF_TRUSTED_ORIGINS must be a list"
    for origin in origins:
        if not isinstance(origin, str) or not origin.strip():
            return "CSRF_TRUSTED_ORIGINS must not contain empty entries"
        parsed = urlparse(origin.strip())
        if parsed.scheme != "https" or not parsed.netloc:
            return "CSRF_TRUSTED_ORIGINS entries must be absolute https:// origins"
    return None


def validate_production_config(config: Mapping[str, object]) -> None:
    """Raise ImproperlyConfigured when production settings are incomplete or unsafe."""
    errors: list[str] = []

    secret_problem = _secret_key_problem(config.get("secret_key"))
    if secret_problem:
        errors.append(secret_problem)

    if config.get("debug") is not False:
        errors.append("DEBUG must be explicitly false")

    host_problem = _allowed_hosts_problem(config.get("allowed_hosts"))
    if host_problem:
        errors.append(host_problem)

    csrf_problem = _csrf_origins_problem(config.get("csrf_trusted_origins", []))
    if csrf_problem:
        errors.append(csrf_problem)

    database_problem, _ = _required_absolute_path_problem(
        config.get("database_path"), "DATABASE_PATH", expect_directory=False
    )
    if database_problem:
        errors.append(database_problem)

    media_problem, media_path = _required_absolute_path_problem(
        config.get("private_media_root"), "PRIVATE_MEDIA_ROOT", expect_directory=True
    )
    if media_problem:
        errors.append(media_problem)

    static_problem, static_path = _required_absolute_path_problem(
        config.get("static_root"), "STATIC_ROOT", expect_directory=True, must_exist=False
    )
    if static_problem:
        errors.append(static_problem)

    base_dir = config.get("base_dir")
    if media_path is not None and isinstance(base_dir, (str, Path)):
        resolved_base = Path(base_dir).resolve()
        if media_path.is_relative_to(resolved_base):
            errors.append("PRIVATE_MEDIA_ROOT must be outside the repository")
    if media_path is not None and static_path is not None:
        if media_path == static_path or media_path.is_relative_to(static_path):
            errors.append("PRIVATE_MEDIA_ROOT must not be inside STATIC_ROOT")
        if static_path.is_relative_to(media_path):
            errors.append("STATIC_ROOT must not be inside PRIVATE_MEDIA_ROOT")

    source_problem = _source_url_problem(config.get("app_source_url"))
    if source_problem:
        errors.append(source_problem)

    if config.get("session_cookie_secure") is not True:
        errors.append("SESSION_COOKIE_SECURE must be true")
    if config.get("csrf_cookie_secure") is not True:
        errors.append("CSRF_COOKIE_SECURE must be true")
    if config.get("session_cookie_httponly") is not True:
        errors.append("SESSION_COOKIE_HTTPONLY must be true")

    if config.get("axes_enabled") is not True:
        errors.append("django-axes must be enabled")
    if config.get("axes_installed") is not True:
        errors.append("axes must be in INSTALLED_APPS")
    if config.get("axes_middleware") is not True:
        errors.append("axes.middleware.AxesMiddleware must be in MIDDLEWARE")
    if config.get("axes_backend") is not True:
        errors.append("axes.backends.AxesStandaloneBackend must be in AUTHENTICATION_BACKENDS")

    if errors:
        details = "\n- ".join(errors)
        raise ImproperlyConfigured(
            f"Production settings are incomplete or insecure:\n- {details}"
        )
