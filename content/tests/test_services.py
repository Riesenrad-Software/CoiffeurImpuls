"""Tests for central contact/directions helpers."""

from __future__ import annotations

from django.test import SimpleTestCase, override_settings

from content.services import (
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

    def test_international_00_prefix_is_normalized(self):
        self.assertEqual(
            normalize_phone_number("0041 44 123 45 67"), "+41441234567"
        )
        self.assertEqual(
            normalize_phone_number("0049 30 123456"), "+4930123456"
        )

    def test_swiss_optional_trunk_zero_after_country_code_is_removed(self):
        self.assertEqual(
            normalize_phone_number("+41 (0)44 123 45 67"), "+41441234567"
        )
        self.assertEqual(
            normalize_phone_number("0041 (0)44 123 45 67"), "+41441234567"
        )

    def test_implausibly_short_swiss_numbers_are_rejected(self):
        for value in ("044 123 45", "044 123", "+41 44 123", "0041 44 123"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_phone_number(value)

    def test_whitespace_and_punctuation_are_removed(self):
        self.assertEqual(
            normalize_phone_number(" +41-44/123.45.67 "), "+41441234567"
        )

    def test_empty_input_is_valid_and_returns_empty_string(self):
        self.assertEqual(normalize_phone_number(""), "")
        self.assertEqual(normalize_phone_number("   "), "")

    def test_invalid_non_empty_input_raises_value_error(self):
        for value in (
            "keine Nummer",
            "12345",
            "+41 44",
            "044 123 45 67 abc",
            "...",
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_phone_number(value)

    def test_non_string_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            normalize_phone_number(None)

    def test_phone_href_returns_tel_uri_only_for_valid_numbers(self):
        self.assertEqual(phone_href("044 123 45 67"), "tel:+41441234567")
        self.assertEqual(phone_href("+41 44 123 45 67"), "tel:+41441234567")
        self.assertEqual(phone_href(""), "")

    def test_phone_href_propagates_invalid_input_error(self):
        with self.assertRaises(ValueError):
            phone_href("keine Nummer")


class AddressHelperTests(SimpleTestCase):
    def test_address_lines_skips_empty_parts(self):
        self.assertEqual(
            address_lines("Bahnhofstrasse 1", "8000", "Zürich"),
            ["Bahnhofstrasse 1", "8000 Zürich"],
        )
        self.assertEqual(address_lines("", "8000", "Zürich"), ["8000 Zürich"])
        self.assertEqual(
            address_lines("Bahnhofstrasse 1", "", "Zürich"),
            ["Bahnhofstrasse 1", "Zürich"],
        )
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

    @override_settings(
        DIRECTIONS_URL_TEMPLATE="https://maps.example.invalid/?q={destination}"
    )
    def test_directions_url_respects_configured_template(self):
        self.assertEqual(
            directions_url("Bahnhofstrasse 1", "8000", "Zürich"),
            "https://maps.example.invalid/?q=Bahnhofstrasse+1%2C+8000+Z%C3%BCrich",
        )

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

    def test_template_without_destination_placeholder_is_rejected(self):
        with self.assertRaises(ValueError):
            directions_url(
                "Bahnhofstrasse 1",
                "8000",
                "Zürich",
                template="https://maps.example.invalid/",
            )
