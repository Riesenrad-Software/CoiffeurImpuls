"""Fixed editorial content models.

The site has a fixed structure: one site-settings row, one row per content
section, two legal pages and any number of announcements. There is no generic
page or menu model.
"""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from content.fields import SanitizedHTMLField
from content.validators import validate_phone_number

SITE_SETTINGS_PK = 1
SECTION_KEYS = ("title", "welcome", "hier_jetzt", "impulse", "wann_wo")
LEGAL_PAGE_KEYS = ("impressum", "datenschutz")


class SiteSettings(models.Model):
    """Central contact data used consistently across the site (singleton)."""

    company_name = models.CharField("Firmenname", max_length=120, blank=True)
    street = models.CharField("Strasse und Hausnummer", max_length=120, blank=True)
    postal_code = models.CharField("Postleitzahl", max_length=20, blank=True)
    city = models.CharField("Ort", max_length=120, blank=True)
    phone = models.CharField(
        "Telefonnummer",
        max_length=40,
        blank=True,
        validators=[validate_phone_number],
    )
    updated_at = models.DateTimeField("Zuletzt geändert", auto_now=True)

    class Meta:
        verbose_name = "Website-Einstellungen"
        verbose_name_plural = "Website-Einstellungen"
        constraints = [
            models.CheckConstraint(
                condition=Q(id=SITE_SETTINGS_PK),
                name="content_sitesettings_singleton_pk",
            ),
        ]

    def __str__(self) -> str:
        return self.company_name or "Website-Einstellungen"

    @classmethod
    def get_solo(cls) -> "SiteSettings":
        """Return the singleton row, creating an empty fallback row if missing."""
        settings_obj, _ = cls.objects.get_or_create(pk=SITE_SETTINGS_PK)
        return settings_obj

    def clean(self) -> None:
        super().clean()
        if self.pk not in (None, SITE_SETTINGS_PK):
            raise ValidationError(
                "Website-Einstellungen unterstützen genau einen Datensatz."
            )

    def save(self, *args, **kwargs):
        if self.pk is None:
            self.pk = SITE_SETTINGS_PK
        if self.pk != SITE_SETTINGS_PK:
            raise ValidationError(
                "Website-Einstellungen unterstützen genau einen Datensatz."
            )
        super().save(*args, **kwargs)


class SectionContent(models.Model):
    """Editable texts for the fixed sections of the one-pager."""

    class Key(models.TextChoices):
        TITLE = "title", "Titelbereich"
        WELCOME = "welcome", "Willkommen"
        HIER_JETZT = "hier_jetzt", "Hier & Jetzt"
        IMPULSE = "impulse", "Impulse"
        WANN_WO = "wann_wo", "Wann & Wo"

    key = models.CharField(
        "Abschnitt",
        max_length=20,
        choices=Key.choices,
        unique=True,
    )
    heading = models.CharField("Überschrift", max_length=200, blank=True)
    body = SanitizedHTMLField("Text", blank=True)
    hours_text = models.TextField("Öffnungszeiten", blank=True)
    updated_at = models.DateTimeField("Zuletzt geändert", auto_now=True)

    class Meta:
        verbose_name = "Abschnittsinhalt"
        verbose_name_plural = "Abschnittsinhalte"
        ordering = ["key"]
        constraints = [
            models.CheckConstraint(
                condition=Q(key__in=SECTION_KEYS),
                name="content_sectioncontent_key_valid",
            ),
        ]

    def __str__(self) -> str:
        return self.get_key_display()

    @classmethod
    def get_for_key(cls, key: str) -> "SectionContent":
        """Return the row for a fixed section key, creating a fallback if missing."""
        if key not in cls.Key.values:
            raise ValueError(f"Unknown section key: {key!r}")
        obj, _ = cls.objects.get_or_create(key=key)
        return obj


class LegalPage(models.Model):
    """Editable legal pages (Impressum and Datenschutzerklärung)."""

    class Key(models.TextChoices):
        IMPRESSUM = "impressum", "Impressum"
        DATENSCHUTZ = "datenschutz", "Datenschutzerklärung"

    key = models.CharField(
        "Seite",
        max_length=20,
        choices=Key.choices,
        unique=True,
    )
    title = models.CharField("Titel", max_length=200, blank=True)
    body = SanitizedHTMLField("Inhalt", blank=True)
    updated_at = models.DateTimeField("Zuletzt geändert", auto_now=True)

    class Meta:
        verbose_name = "Rechtliche Seite"
        verbose_name_plural = "Rechtliche Seiten"
        ordering = ["key"]
        constraints = [
            models.CheckConstraint(
                condition=Q(key__in=LEGAL_PAGE_KEYS),
                name="content_legalpage_key_valid",
            ),
        ]

    def __str__(self) -> str:
        return self.get_key_display()

    @classmethod
    def get_for_key(cls, key: str) -> "LegalPage":
        """Return the row for a fixed legal key, creating a fallback if missing."""
        if key not in cls.Key.values:
            raise ValueError(f"Unknown legal page key: {key!r}")
        obj, _ = cls.objects.get_or_create(key=key)
        return obj


class Announcement(models.Model):
    """Time-boxed notice displayed on the public site while active."""

    title = models.CharField("Titel", max_length=200)
    body = models.TextField("Text")
    start_date = models.DateField("Startdatum")
    end_date = models.DateField("Enddatum")
    is_active = models.BooleanField("Aktiv", default=True)
    created_at = models.DateTimeField("Erstellt am", auto_now_add=True)
    updated_at = models.DateTimeField("Zuletzt geändert", auto_now=True)

    class Meta:
        verbose_name = "Mitteilung"
        verbose_name_plural = "Mitteilungen"
        ordering = ["start_date", "id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="content_announcement_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError(
                {"end_date": "Das Enddatum darf nicht vor dem Startdatum liegen."}
            )
