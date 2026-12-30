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
_COOKIE_REQUIREMENTS = (
    ("session_cookie_secure", "SESSION_COOKIE_SECURE must be true"),
    ("csrf_cookie_secure", "CSRF_COOKIE_SECURE must be true"),
    ("session_cookie_httponly", "SESSION_COOKIE_HTTPONLY must be true"),
)
_AXES_REQUIREMENTS = (
    ("axes_enabled", "django-axes must be enabled"),
    ("axes_installed", "axes must be in INSTALLED_APPS"),
    ("axes_middleware", "axes.middleware.AxesMiddleware must be in MIDDLEWARE"),
    (
        "axes_backend",
        "axes.backends.AxesStandaloneBackend must be in AUTHENTICATION_BACKENDS",
    ),
)


def _present_problems(*problems: str | None) -> list[str]:
    return [problem for problem in problems if problem is not None]


def _required_true_problems(
    config: Mapping[str, object],
    requirements: tuple[tuple[str, str], ...],
) -> list[str]:
    return [
        message for key, message in requirements if config.get(key) is not True
    ]


def _is_https_url(value: str) -> bool:
    parsed = urlparse(value.strip())
    return parsed.scheme == "https" and bool(parsed.netloc)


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


def _debug_problem(debug: object) -> str | None:
    return None if debug is False else "DEBUG must be explicitly false"


def _source_url_problem(raw_url: object) -> str | None:
    if not isinstance(raw_url, str) or not raw_url.strip():
        return "APP_SOURCE_URL is missing"
    if not _is_https_url(raw_url):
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
        if not _is_https_url(origin):
            return "CSRF_TRUSTED_ORIGINS entries must be absolute https:// origins"
    return None


def _missing_or_relative_path_problem(raw_path: object, label: str) -> str | None:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return f"{label} is missing"
    if not Path(raw_path).is_absolute():
        return f"{label} must be an absolute path"
    return None


def _parent_directory_problem(path: Path, label: str) -> str | None:
    if not path.parent.is_dir():
        return f"{label} parent directory does not exist"
    if not os.access(path.parent, os.W_OK):
        return f"{label} parent directory is not writable"
    return None


def _existing_directory_problem(path: Path, label: str) -> str | None:
    if not path.is_dir():
        return f"{label} must be a directory"
    if not os.access(path, os.W_OK):
        return f"{label} directory is not writable"
    return None


def _directory_path_problem(
    raw_path: object,
    label: str,
    *,
    must_exist: bool = True,
) -> tuple[str | None, Path | None]:
    problem = _missing_or_relative_path_problem(raw_path, label)
    if problem:
        return problem, None

    resolved = Path(raw_path).resolve()
    if resolved.exists():
        return _existing_directory_problem(resolved, label), resolved
    if must_exist:
        return f"{label} directory does not exist", resolved
    return _parent_directory_problem(resolved, label), resolved


def _existing_file_problem(path: Path, label: str) -> str | None:
    if path.is_dir():
        return f"{label} must be a file path, not a directory"
    if not os.access(path, os.W_OK):
        return f"{label} file is not writable"
    return _parent_directory_problem(path, label)


def _file_path_problem(
    raw_path: object,
    label: str,
) -> tuple[str | None, Path | None]:
    problem = _missing_or_relative_path_problem(raw_path, label)
    if problem:
        return problem, None

    resolved = Path(raw_path).resolve()
    if resolved.exists():
        return _existing_file_problem(resolved, label), resolved
    return _parent_directory_problem(resolved, label), resolved


def _repository_containment_problem(
    media_path: Path | None,
    base_dir: object,
) -> str | None:
    if media_path is None or not isinstance(base_dir, (str, Path)):
        return None
    if media_path.is_relative_to(Path(base_dir).resolve()):
        return "PRIVATE_MEDIA_ROOT must be outside the repository"
    return None


def _overlap_problems(
    media_path: Path | None,
    static_path: Path | None,
) -> list[str]:
    if media_path is None or static_path is None:
        return []

    problems: list[str] = []
    if media_path == static_path or media_path.is_relative_to(static_path):
        problems.append("PRIVATE_MEDIA_ROOT must not be inside STATIC_ROOT")
    if static_path.is_relative_to(media_path):
        problems.append("STATIC_ROOT must not be inside PRIVATE_MEDIA_ROOT")
    return problems


def _basic_setting_problems(config: Mapping[str, object]) -> list[str]:
    return _present_problems(
        _secret_key_problem(config.get("secret_key")),
        _debug_problem(config.get("debug")),
        _allowed_hosts_problem(config.get("allowed_hosts")),
        _csrf_origins_problem(config.get("csrf_trusted_origins", [])),
    )


def _path_problems(config: Mapping[str, object]) -> list[str]:
    database_problem, _ = _file_path_problem(
        config.get("database_path"), "DATABASE_PATH"
    )
    media_problem, media_path = _directory_path_problem(
        config.get("private_media_root"), "PRIVATE_MEDIA_ROOT"
    )
    static_problem, static_path = _directory_path_problem(
        config.get("static_root"), "STATIC_ROOT", must_exist=False
    )

    problems = _present_problems(database_problem, media_problem, static_problem)
    problems.extend(
        _present_problems(
            _repository_containment_problem(media_path, config.get("base_dir"))
        )
    )
    problems.extend(_overlap_problems(media_path, static_path))
    return problems


def _source_url_problems(config: Mapping[str, object]) -> list[str]:
    return _present_problems(_source_url_problem(config.get("app_source_url")))


def _cookie_flag_problems(config: Mapping[str, object]) -> list[str]:
    return _required_true_problems(config, _COOKIE_REQUIREMENTS)


def _axes_problems(config: Mapping[str, object]) -> list[str]:
    return _required_true_problems(config, _AXES_REQUIREMENTS)


def _collect_validation_errors(config: Mapping[str, object]) -> list[str]:
    errors: list[str] = []
    errors.extend(_basic_setting_problems(config))
    errors.extend(_path_problems(config))
    errors.extend(_source_url_problems(config))
    errors.extend(_cookie_flag_problems(config))
    errors.extend(_axes_problems(config))
    return errors


def validate_production_config(config: Mapping[str, object]) -> None:
    """Raise ImproperlyConfigured when production settings are incomplete or unsafe."""
    errors = _collect_validation_errors(config)
    if not errors:
        return

    details = "\n- ".join(errors)
    raise ImproperlyConfigured(
        f"Production settings are incomplete or insecure:\n- {details}"
    )
