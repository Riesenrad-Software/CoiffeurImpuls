"""Domain helpers for central contact data, phone links and directions URLs."""

from __future__ import annotations

import re
from urllib.parse import quote_plus

from django.conf import settings

DEFAULT_DIRECTIONS_URL_TEMPLATE = (
    "https://www.google.com/maps/dir/?api=1&destination={destination}"
)

_PHONE_SEPARATORS_RE = re.compile(r"[\s./()\-]")


def _compact_phone(value: str) -> str:
    return _PHONE_SEPARATORS_RE.sub("", value.strip())


def _is_plausible_international_digits(digits: str) -> bool:
    # E.164 allows up to 15 ASCII digits; the minimum guards against obviously
    # incomplete input without rejecting short local numbers.
    return (
        7 <= len(digits) <= 15
        and digits.isascii()
        and digits.isdigit()
        and not digits.startswith("0")
    )


def normalize_phone_number(value: str) -> str:
    """Return a normalized E.164 number for display input, or ``""`` when invalid.

    A leading Swiss trunk ``0`` becomes ``+41``. A value that already starts
    with ``+`` is preserved apart from whitespace and punctuation.
    """
    compact = _compact_phone(value or "")
    if not compact:
        return ""

    if compact.startswith("+"):
        digits = compact[1:]
        if not _is_plausible_international_digits(digits):
            return ""
        return f"+{digits}"

    if compact.startswith("0"):
        digits = compact[1:]
        if not (digits.isascii() and digits.isdigit()):
            return ""
        international = f"41{digits}"
        if not _is_plausible_international_digits(international):
            return ""
        return f"+{international}"

    return ""


def phone_href(value: str) -> str:
    """Return a ``tel:`` URI for ``value`` or ``""`` when no valid number exists."""
    normalized = normalize_phone_number(value)
    if not normalized:
        return ""
    return f"tel:{normalized}"


def address_lines(street: str, postal_code: str, city: str) -> list[str]:
    """Return the non-empty address lines for display."""
    lines: list[str] = []
    street_line = (street or "").strip()
    if street_line:
        lines.append(street_line)

    locality = " ".join(
        part for part in ((postal_code or "").strip(), (city or "").strip()) if part
    )
    if locality:
        lines.append(locality)
    return lines


def format_address(street: str, postal_code: str, city: str) -> str:
    """Return the complete address as a single comma-separated line."""
    return ", ".join(address_lines(street, postal_code, city))


def directions_url(
    street: str,
    postal_code: str,
    city: str,
    *,
    template: str | None = None,
) -> str:
    """Return an external directions link for the address, or ``""`` if incomplete."""
    destination = format_address(street, postal_code, city)
    if not destination:
        return ""

    url_template = template or getattr(
        settings, "DIRECTIONS_URL_TEMPLATE", DEFAULT_DIRECTIONS_URL_TEMPLATE
    )
    return url_template.format(destination=quote_plus(destination))
