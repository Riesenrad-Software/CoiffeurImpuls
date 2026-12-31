"""Shared helpers for tests."""

from __future__ import annotations

import re
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command

TEST_PASSWORD = "correct-password-for-test"

_CSRF_TOKEN_RE = re.compile(r'name="csrfmiddlewaretoken" value="([^"]+)"')


def ensure_redaktion_group():
    """Create/update the editorial group and return it."""
    call_command("ensure_redaktion_group", stdout=StringIO())
    return Group.objects.get(name="Redaktion")


def create_user(username: str, *, groups=()):
    user = get_user_model().objects.create_user(
        username=username,
        password=TEST_PASSWORD,
        is_staff=False,
        is_superuser=False,
    )
    if groups:
        user.groups.add(*groups)
    return user


def create_editor(username: str = "redakteurin"):
    return create_user(username, groups=[ensure_redaktion_group()])


def create_superuser(username: str = "technischer-admin"):
    return get_user_model().objects.create_superuser(
        username=username,
        email=f"{username}@example.invalid",
        password=TEST_PASSWORD,
    )


def extract_csrf_token(response) -> str:
    match = _CSRF_TOKEN_RE.search(response.content.decode("utf-8"))
    if match is None:
        raise AssertionError("No CSRF token found in response content.")
    return match.group(1)
