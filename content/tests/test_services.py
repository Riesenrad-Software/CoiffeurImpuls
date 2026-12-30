"""Tests for central contact/directions helpers."""

from __future__ import annotations

from django.test import SimpleTestCase

from content.services import (
    DEFAULT_DIRECTIONS_URL_TEMPLATE,
    address_lines,
    directions_url,
    format_address,
    normalize_phone_number,
    phone_href,
)


class PhoneNormalizationTests(SimpleTestCase):
    def test_swiss_leading_zero_becomes_country_code(self):
        self.assertEqual(normalize_phone_number("044 123 45 67"), "+41441234567")
        self.assertEqual(normalize_phone_number("0441234567"), "+41441234567")

    def test_international_prefix_is_preserved(self):
        self.assertEqual(normalize_phone_number("+41 44 123 45 67"), "+41441234567")
        self.assertEqual(normalize_phone_number("+49 (30) 123456"), "+4930123456")

    def test_whitespace_and_punctuation_are_removed(self):
        self.assertEqual(
            normalize_phone_number(" +41-44/123.45.67 "), "+41441234567"
        )

    def test_missing_or_invalid_values_return_empty_string(self):
        self.assertEqual(normalize_phone_number(""), "")
        self.assertEqual(normalize_phone_number("   "), "")
        self.assertEqual(normalize_phone_number("keine Nummer"), "")
        self.assertEqual(normalize_phone_number("12345"), "")
        self.assertEqual(normalize_phone_number("+41 44"), "")
        self.assertEqual(normalize_phone_number("044 123 45 67 abc"), "")

    def test_phone_href_returns_tel_uri_only_for_valid_numbers(self):
        self.assertEqual(phone_href("044 123 45 67"), "tel:+41441234567")
        self.assertEqual(phone_href("+41 44 123 45 67"), "tel:+41441234567")
        self.assertEqual(phone_href(""), "")
        self.assertEqual(phone_href("keine Nummer"), "")


class AddressHelperTests(SimpleTestCase):
    def test_address_lines_skips_empty_parts(self):
        self.assertEqual(
            address_lines("Bahnhofstrasse 1", "8000", "Zürich"),
            ["Bahnhofstrasse 1", "8000 Zürich"],
        )
        self.assertEqual(address_lines("", "8000", "Zürich"), ["8000 Zürich"])
        self.assertEqual(address_lines("Bahnhofstrasse 1", "", "Zürich"), ["Bahnhofstrasse 1", "Zürich"])
        self.assertEqual(address_lines("", "", ""), [])

    def test_format_address_joins_lines(self):
        self.assertEqual(
            format_address("Bahnhofstrasse 1", "8000", "Zürich"),
            "Bahnhofstrasse 1, 8000 Zürich",
        )
        self.assertEqual(format_address("", "", ""), "")


class DirectionsUrlTests(SimpleTestCase):
    def test_directions_url_encodes_the_central_address(self):
        url = directions_url("Bahnhofstrasse 1", "8000", "Zürich")

        self.assertEqual(
            url,
            "https://www.google.com/maps/dir/?api=1&destination="
            "Bahnhofstrasse+1%2C+8000+Z%C3%BCrich",
        )

    def test_directions_url_is_empty_without_address(self):
        self.assertEqual(directions_url("", "", ""), "")

    def test_custom_template_is_supported(self):
        url = directions_url(
            "Bahnhofstrasse 1",
            "8000",
            "Zürich",
            template="https://maps.example.invalid/?q={destination}",
        )

        self.assertEqual(
            url,
            "https://maps.example.invalid/?q=Bahnhofstrasse+1%2C+8000+Z%C3%BCrich",
        )
        self.assertIn("{destination}", DEFAULT_DIRECTIONS_URL_TEMPLATE)
