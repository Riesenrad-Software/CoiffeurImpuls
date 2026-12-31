"""Domain helpers for central contact data, phone links and directions URLs."""

from __future__ import annotations

import re
from urllib.parse import quote_plus

from django.conf import settings

_PHONE_SEPARATORS_RE = re.compile(r"[\s./()\-]")
_SWISS_COUNTRY_CODE = "41"
_SWISS_NATIONAL_DIGITS = 9


def _compact_phone(value: str) -> str:
    return _PHONE_SEPARATORS_RE.sub("", value.strip())


def _valid_international_digits(digits: str) -> bool:
    return (
        7 <= len(digits) <= 15
        and digits.isascii()
        and digits.isdigit()
        and not digits.startswith("0")
    )


def _normalize_international_digits(digits: str, original: str) -> str:
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError(f"Invalid phone number: {original!r}")

    # Swiss numbers are sometimes written as +41 (0)44 ...; remove the
    # optional trunk zero before checking the Swiss national number.
    if digits.startswith(f"{_SWISS_COUNTRY_CODE}0"):
        digits = _SWISS_COUNTRY_CODE + digits[len(_SWISS_COUNTRY_CODE) + 1 :]

    if digits.startswith(_SWISS_COUNTRY_CODE):
        national = digits[len(_SWISS_COUNTRY_CODE) :]
        if len(national) != _SWISS_NATIONAL_DIGITS:
            raise ValueError(f"Invalid phone number: {original!r}")
        return f"+{digits}"

    if not _valid_international_digits(digits):
        raise ValueError(f"Invalid phone number: {original!r}")
    return f"+{digits}"


def normalize_phone_number(value: str) -> str:
    """Return a normalized E.164 number for display input.

    Empty or whitespace-only input is a valid "not configured" state and
    returns ``""``. Any other value that cannot be normalized as a phone
    number raises ``ValueError`` instead of silently producing no link.

    A leading Swiss trunk ``0`` becomes ``+41``; an international ``+`` or
    ``00`` prefix is accepted; and the optional Swiss trunk zero in notation
    such as ``+41 (0)44 ...`` is removed. Swiss national numbers must have
    nine digits. Empty or whitespace-only input is a valid "not configured"
    state and returns ``""``; any other value that cannot be normalized raises
    ``ValueError``.
    """
    if not isinstance(value, str):
        raise TypeError("phone number must be a string")

    stripped = value.strip()
    if not stripped:
        return ""

    compact = _compact_phone(stripped)
    if not compact:
        raise ValueError(f"Invalid phone number: {value!r}")

    if compact.startswith("+"):
        return _normalize_international_digits(compact[1:], value)

    if compact.startswith("00"):
        return _normalize_international_digits(compact[2:], value)

    if compact.startswith("0"):
        return _normalize_international_digits(
            f"{_SWISS_COUNTRY_CODE}{compact[1:]}", value
        )

    raise ValueError(f"Invalid phone number: {value!r}")


def phone_href(value: str) -> str:
    """Return a ``tel:`` URI for ``value`` or ``""`` for empty input.

    Invalid non-empty input raises ``ValueError`` through
    :func:`normalize_phone_number`.
    """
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
    """Return an external directions link for the address, or ``""`` if empty.

    The template comes from ``settings.DIRECTIONS_URL_TEMPLATE`` unless an
    explicit template is supplied. A template without the ``{destination}``
    placeholder violates the contract and raises ``ValueError``.
    """
    destination = format_address(street, postal_code, city)
    if not destination:
        return ""

    url_template = (
        settings.DIRECTIONS_URL_TEMPLATE if template is None else template
    )
    if "{destination}" not in url_template:
        raise ValueError("Directions URL template must contain {destination}.")
    return url_template.format(destination=quote_plus(destination))
