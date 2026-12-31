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


class SectionKey(models.TextChoices):
    TITLE = "title", "Titelbereich"
    WELCOME = "welcome", "Willkommen"
    HIER_JETZT = "hier_jetzt", "Hier & Jetzt"
    IMPULSE = "impulse", "Impulse"
    WANN_WO = "wann_wo", "Wann & Wo"


SECTION_KEYS = tuple(SectionKey.values)


class LegalPageKey(models.TextChoices):
    IMPRESSUM = "impressum", "Impressum"
    DATENSCHUTZ = "datenschutz", "Datenschutzerklärung"


LEGAL_PAGE_KEYS = tuple(LegalPageKey.values)


class FixedContentQuerySet(models.QuerySet):
    """Prevent bulk deletion and key changes of migration-seeded rows."""

    def delete(self):
        raise ValidationError(self.model.delete_error_message)

    def update(self, **kwargs):
        if "key" in kwargs and hasattr(self.model, "key_change_error_message"):
            raise ValidationError({"key": self.model.key_change_error_message})
        return super().update(**kwargs)


class CannotBeDeletedMixin:
    """Protect fixed, migration-seeded rows from deletion."""

    delete_error_message = "Fester Inhalt kann nicht gelöscht werden."

    def delete(self, *args, **kwargs):
        raise ValidationError(self.delete_error_message)



class ImmutableKeyMixin(CannotBeDeletedMixin):
    """Protect fixed, migration-seeded rows from key changes."""

    key_change_error_message = "Der Schlüssel kann nicht geändert werden."

    def _stored_key(self) -> str | None:
        if self.pk is None:
            return None
        return (
            type(self)
            .objects.filter(pk=self.pk)
            .values_list("key", flat=True)
            .first()
        )

    def _validate_key_unchanged(self) -> None:
        stored_key = self._stored_key()
        if stored_key is not None and stored_key != self.key:
            raise ValidationError({"key": self.key_change_error_message})

    def clean(self) -> None:
        super().clean()
        self._validate_key_unchanged()

    def save(self, *args, **kwargs):
        self._validate_key_unchanged()
        super().save(*args, **kwargs)


class SiteSettings(CannotBeDeletedMixin, models.Model):
    """Central contact data used consistently across the site (singleton)."""

    objects = FixedContentQuerySet.as_manager()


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
        """Return the seeded singleton row; never creates it on demand."""
        return cls.objects.get(pk=SITE_SETTINGS_PK)

    def clean(self) -> None:
        super().clean()
        if self.pk not in (None, SITE_SETTINGS_PK):
            raise ValidationError(
                "Website-Einstellungen unterstützen genau einen Datensatz."
            )

    def save(self, *args, **kwargs):
        if self._state.adding:
            raise ValidationError(
                "Website-Einstellungen werden durch die Datenmigration angelegt und "
                "müssen über den vorhandenen Datensatz bearbeitet werden."
            )
        if self.pk != SITE_SETTINGS_PK:
            raise ValidationError(
                "Website-Einstellungen unterstützen genau einen Datensatz."
            )
        self.full_clean()
        super().save(*args, **kwargs)

    delete_error_message = "Website-Einstellungen können nicht gelöscht werden."


class SectionContent(ImmutableKeyMixin, models.Model):
    """Editable texts for the fixed sections of the one-pager."""

    objects = FixedContentQuerySet.as_manager()

    key = models.CharField(
        "Abschnitt",
        max_length=20,
        choices=SectionKey.choices,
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

    key_change_error_message = "Der Abschnittsschlüssel kann nicht geändert werden."
    delete_error_message = "Abschnittsinhalte können nicht gelöscht werden."

    @classmethod
    def get_for_key(cls, key: str) -> "SectionContent":
        """Return the seeded row for a fixed section key; never creates it."""
        if key not in SectionKey.values:
            raise ValueError(f"Unknown section key: {key!r}")
        return cls.objects.get(key=key)


class LegalPage(ImmutableKeyMixin, models.Model):
    """Editable legal pages (Impressum and Datenschutzerklärung)."""

    objects = FixedContentQuerySet.as_manager()

    key = models.CharField(
        "Seite",
        max_length=20,
        choices=LegalPageKey.choices,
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

    key_change_error_message = "Der Seitenschlüssel kann nicht geändert werden."
    delete_error_message = "Rechtliche Seiten können nicht gelöscht werden."

    @classmethod
    def get_for_key(cls, key: str) -> "LegalPage":
        """Return the seeded row for a fixed legal key; never creates it."""
        if key not in LegalPageKey.values:
            raise ValueError(f"Unknown legal page key: {key!r}")
        return cls.objects.get(key=key)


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
