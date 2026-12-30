"""Allowlist sanitizer tests for editorial rich text (WP-02)."""

from __future__ import annotations

from django.test import SimpleTestCase

from content.sanitizers import sanitize_html


class SanitizeHtmlTests(SimpleTestCase):
    def test_preserves_allowed_rich_text_subset(self):
        html = (
            "<p>Hallo <strong>Welt</strong> und <em>mehr</em><br>Zeile</p>"
            "<ul><li>Eins</li></ul><ol><li>Zwei</li></ol>"
            '<p><a href="https://example.ch" title="Link" target="_blank" '
            'rel="nofollow">Text</a></p>'
        )

        self.assertEqual(
            sanitize_html(html),
            "<p>Hallo <strong>Welt</strong> und <em>mehr</em><br>Zeile</p>"
            "<ul><li>Eins</li></ul><ol><li>Zwei</li></ol>"
            '<p><a href="https://example.ch" title="Link" '
            'rel="noopener noreferrer">Text</a></p>',
        )

    def test_removes_script_and_event_handlers(self):
        html = (
            '<p onclick="evil()">Text<script>alert(1)</script></p>'
            '<img src=x onerror=alert(1)>'
        )

        self.assertEqual(sanitize_html(html), "<p>Text</p>")

    def test_removes_dangerous_link_schemes(self):
        html = (
            '<a href="javascript:alert(1)">x</a>'
            '<a href="data:text/html,foo">y</a>'
            '<a href="vbscript:msgbox(1)">z</a>'
        )

        result = sanitize_html(html)

        self.assertEqual(
            result,
            '<a rel="noopener noreferrer">x</a>'
            '<a rel="noopener noreferrer">y</a>'
            '<a rel="noopener noreferrer">z</a>',
        )

    def test_allows_http_https_mailto_tel_and_relative_links(self):
        html = (
            '<a href="http://example.ch">http</a>'
            '<a href="https://example.ch">https</a>'
            '<a href="mailto:info@example.ch">mail</a>'
            '<a href="tel:+41441234567">tel</a>'
            '<a href="/#willkommen">relative</a>'
        )

        result = sanitize_html(html)

        for fragment in (
            'href="http://example.ch"',
            'href="https://example.ch"',
            'href="mailto:info@example.ch"',
            'href="tel:+41441234567"',
            'href="/#willkommen"',
        ):
            self.assertIn(fragment, result)

    def test_strips_protocol_relative_external_links(self):
        for url in ("//example.com/path", "//evil.example"):
            with self.subTest(url=url):
                self.assertEqual(
                    sanitize_html(f'<a href="{url}">x</a>'),
                    '<a rel="noopener noreferrer">x</a>',
                )

    def test_strips_style_class_and_unknown_tags(self):
        html = '<div class="x" style="color:red"><span>Text</span></div>'

        self.assertEqual(sanitize_html(html), "Text")

    def test_strips_style_and_class_from_allowed_tags(self):
        html = '<p style="color:red" class="foo">Absatz</p>'

        self.assertEqual(sanitize_html(html), "<p>Absatz</p>")

    def test_removes_embedded_and_unsupported_elements(self):
        html = (
            "<iframe src='https://evil.invalid'></iframe>"
            "<svg><circle></circle></svg>"
            "<style>p{color:red}</style>"
            "<form><input name='x'></form>"
            "<table><tr><td>Zelle</td></tr></table>"
        )

        result = sanitize_html(html)

        for forbidden in ("<iframe", "<svg", "<style", "<form", "<input", "<table"):
            self.assertNotIn(forbidden, result)

    def test_strips_comments(self):
        self.assertEqual(sanitize_html("<!-- secret --><p>x</p>"), "<p>x</p>")

    def test_sanitization_is_idempotent(self):
        html = (
            '<p onclick="evil()">Hallo <strong>Welt</strong>'
            '<a href="javascript:alert(1)">Link</a></p>'
        )
        once = sanitize_html(html)

        self.assertEqual(sanitize_html(once), once)

    def test_empty_values_return_empty_string(self):
        self.assertEqual(sanitize_html(""), "")
        self.assertEqual(sanitize_html(None), "")
