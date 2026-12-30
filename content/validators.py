"""Field validators for editorial content."""

from __future__ import annotations

from django.core.exceptions import ValidationError

from content.services import normalize_phone_number


def validate_phone_number(value: str) -> None:
    """Reject non-empty values that cannot be turned into a ``tel:`` link."""
    if not value:
        return
    try:
        normalize_phone_number(value)
    except ValueError as exc:
        raise ValidationError(
            "Bitte geben Sie eine gültige Telefonnummer ein.",
            code="invalid_phone",
        ) from exc
