"""Model fields for editorial rich text."""

from __future__ import annotations

from django.db import models

from content.sanitizers import sanitize_html


class SanitizedHTMLField(models.TextField):
    """Text field that normalizes its value to the allowed rich-text subset on save.

    This is a write-time convenience only. Write paths that bypass
    ``Model.save`` (for example ``QuerySet.update``, raw SQL or fixtures) are
    not covered; the render-time sanitizer (WP-05) remains the authoritative
    protection.
    """

    description = "HTML restricted to the project's allowlisted rich-text subset"

    def pre_save(self, model_instance, add):
        value = getattr(model_instance, self.attname)
        cleaned = sanitize_html(value)
        setattr(model_instance, self.attname, cleaned)
        return cleaned
