"""Small environment helpers with no third-party dependencies."""

from __future__ import annotations

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}


def load_env_file(path: Path) -> None:
    """Load simple KEY=VALUE lines from a local .env file without overriding env vars."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


def parse_bool(value: str, name: str) -> bool:
    """Parse a boolean environment value or fail clearly on invalid input."""
    normalized = value.strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ImproperlyConfigured(f"{name} must be one of true/false, yes/no, on/off, or 1/0.")


def parse_list(value: str) -> list[str]:
    """Parse a comma-separated environment list, ignoring blank entries."""
    return [item.strip() for item in value.split(",") if item.strip()]


def resolve_path(value: str, base_dir: Path) -> Path:
    """Resolve a relative path against the repository root."""
    path = Path(value)
    if path.is_absolute():
        return path
    return base_dir / path
