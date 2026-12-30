"""Shared server-side sanitization for editorial rich text.

The allowlist mirrors ``docs/ARCHITECTURE.md`` section 8: paragraphs, line
breaks, bold/italic, lists and links only. The same configuration is used on
write paths (forms and model fields) and must be reused by the render-time
rich-text tag added in WP-05.
"""

from __future__ import annotations

import nh3

ALLOWED_TAGS = frozenset({"p", "br", "strong", "em", "ul", "ol", "li", "a"})
ALLOWED_ATTRIBUTES = {"a": frozenset({"href", "title"})}
ALLOWED_URL_SCHEMES = frozenset({"http", "https", "mailto", "tel"})
LINK_REL = "noopener noreferrer"


def _keep_safe_relative_url(url: str) -> str | None:
    """Allow relative links but reject protocol-relative external URLs."""
    if url.startswith("//"):
        return None
    return url


def sanitize_html(value: str | None) -> str:
    """Return ``value`` reduced to the project's canonical rich-text subset.

    Unknown tags have their markup removed while their text remains; dangerous
    elements are removed together with their content. Relative URLs are kept
    so internal anchors such as ``/#willkommen`` continue to work.
    """
    if not value:
        return ""

    return nh3.clean(
        value,
        tags=set(ALLOWED_TAGS),
        attributes={tag: set(attributes) for tag, attributes in ALLOWED_ATTRIBUTES.items()},
        url_schemes=set(ALLOWED_URL_SCHEMES),
        link_rel=LINK_REL,
        url_relative=_keep_safe_relative_url,
    )
