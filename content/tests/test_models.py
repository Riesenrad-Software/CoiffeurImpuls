"""Model, constraint and migration tests for WP-02 content models."""

from __future__ import annotations

import importlib
from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase

from content.models import (
    LEGAL_PAGE_KEYS,
    SECTION_KEYS,
    Announcement,
    LegalPage,
    SectionContent,
    SiteSettings,
)


class SeededRowsTests(TestCase):
    def test_singleton_settings_row_exists(self):
        settings_obj = SiteSettings.objects.get(pk=1)

        self.assertEqual(settings_obj.company_name, "")
        self.assertEqual(settings_obj.phone, "")

    def test_fixed_section_rows_exist(self):
        self.assertCountEqual(
            SectionContent.objects.values_list("key", flat=True), SECTION_KEYS
        )

    def test_fixed_legal_rows_exist(self):
        self.assertCountEqual(
            LegalPage.objects.values_list("key", flat=True), LEGAL_PAGE_KEYS
        )

    def test_seed_creates_no_user_accounts(self):
        self.assertEqual(get_user_model().objects.count(), 0)


class SeedMigrationTests(TestCase):
    migration = importlib.import_module("content.migrations.0002_seed_content")

    def _historical_apps(self):
        executor = MigrationExecutor(connection)
        state = executor.loader.project_state([("content", "0002_seed_content")])
        return state.apps

    def test_seed_is_idempotent_and_reversible(self):
        historical_apps = self._historical_apps()
        SiteSettings._base_manager.all().delete()
        SectionContent._base_manager.all().delete()
        LegalPage._base_manager.all().delete()

        self.migration.seed_fixed_content(historical_apps, None)
        self.migration.seed_fixed_content(historical_apps, None)

        self.assertTrue(SiteSettings.objects.filter(pk=1).exists())
        self.assertEqual(SectionContent.objects.count(), len(SECTION_KEYS))
        self.assertEqual(LegalPage.objects.count(), len(LEGAL_PAGE_KEYS))

        self.migration.remove_fixed_content(historical_apps, None)

        self.assertFalse(SiteSettings.objects.exists())
        self.assertFalse(SectionContent.objects.exists())
        self.assertFalse(LegalPage.objects.exists())


class SiteSettingsTests(TestCase):
    def test_get_solo_returns_the_singleton_row(self):
        first = SiteSettings.get_solo()
        second = SiteSettings.get_solo()

        self.assertEqual(first.pk, 1)
        self.assertEqual(second.pk, first.pk)

    def test_get_solo_raises_when_row_is_missing(self):
        SiteSettings._base_manager.all().delete()

        with self.assertRaises(SiteSettings.DoesNotExist):
            SiteSettings.get_solo()

    def test_delete_is_prevented(self):
        settings_obj = SiteSettings.get_solo()

        with self.assertRaises(ValidationError):
            settings_obj.delete()

        self.assertTrue(SiteSettings.objects.filter(pk=1).exists())

    def test_queryset_delete_is_prevented(self):
        with self.assertRaises(ValidationError):
            SiteSettings.objects.all().delete()

        self.assertTrue(SiteSettings.objects.filter(pk=1).exists())

    def test_new_instance_is_saved_with_the_fixed_primary_key(self):
        SiteSettings._base_manager.all().delete()

        settings_obj = SiteSettings(company_name="Salon Test")
        settings_obj.save()

        self.assertEqual(settings_obj.pk, 1)
        self.assertEqual(SiteSettings.objects.count(), 1)

    def test_other_primary_keys_are_rejected_by_validation_and_save(self):
        invalid = SiteSettings(pk=2, company_name="Salon Test")

        with self.assertRaises(ValidationError):
            invalid.full_clean()
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_database_rejects_a_second_row(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SiteSettings.objects.bulk_create(
                    [SiteSettings(id=2, company_name="Salon Test")]
                )

        self.assertEqual(SiteSettings.objects.count(), 1)

    def test_phone_validation_rejects_implausible_values(self):
        settings_obj = SiteSettings.get_solo()
        settings_obj.phone = "044 123 45 67"
        settings_obj.full_clean()

        settings_obj.phone = "keine Nummer"
        with self.assertRaises(ValidationError) as raised:
            settings_obj.full_clean()

        self.assertIn("phone", raised.exception.message_dict)
        self.assertEqual(settings_obj.phone, "keine Nummer")


class SectionContentTests(TestCase):
    def test_get_for_key_returns_existing_row(self):
        existing = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        same = SectionContent.get_for_key("welcome")

        self.assertEqual(existing.pk, same.pk)

    def test_get_for_key_raises_when_row_is_missing(self):
        SectionContent._base_manager.filter(key=SectionContent.Key.TITLE).delete()

        with self.assertRaises(SectionContent.DoesNotExist):
            SectionContent.get_for_key(SectionContent.Key.TITLE)

    def test_get_for_key_rejects_unknown_keys(self):
        with self.assertRaises(ValueError):
            SectionContent.get_for_key("unknown")

    def test_key_cannot_be_changed(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        original_key = section.key
        section.key = SectionContent.Key.TITLE

        with self.assertRaises(ValidationError) as raised:
            section.full_clean()
        self.assertIn("key", raised.exception.message_dict)

        with self.assertRaises(ValidationError):
            section.save()
        with self.assertRaises(ValidationError):
            SectionContent.objects.filter(pk=section.pk).update(
                key=SectionContent.Key.TITLE
            )
        self.assertEqual(
            SectionContent.objects.get(pk=section.pk).key, original_key
        )

    def test_delete_is_prevented(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)

        with self.assertRaises(ValidationError):
            section.delete()

        self.assertTrue(SectionContent.objects.filter(pk=section.pk).exists())

    def test_queryset_delete_is_prevented(self):
        with self.assertRaises(ValidationError):
            SectionContent.objects.all().delete()

        self.assertEqual(SectionContent.objects.count(), len(SECTION_KEYS))

    def test_invalid_key_is_rejected_by_validation(self):
        section = SectionContent(key="unknown")

        with self.assertRaises(ValidationError) as raised:
            section.full_clean()

        self.assertIn("key", raised.exception.message_dict)

    def test_database_rejects_invalid_and_duplicate_keys(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SectionContent.objects.bulk_create([SectionContent(key="unknown")])

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SectionContent.objects.bulk_create(
                    [SectionContent(key=SectionContent.Key.WELCOME)]
                )

    def test_hours_text_keeps_line_breaks(self):
        section = SectionContent.get_for_key(SectionContent.Key.WANN_WO)
        section.hours_text = "Mo–Fr: 09:00–18:00\nSa: 09:00–14:00"
        section.save()

        section.refresh_from_db()
        self.assertEqual(
            section.hours_text, "Mo–Fr: 09:00–18:00\nSa: 09:00–14:00"
        )


class LegalPageTests(TestCase):
    def test_get_for_key_returns_existing_and_rejects_unknown_keys(self):
        existing = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)
        same = LegalPage.get_for_key("impressum")

        self.assertEqual(existing.pk, same.pk)
        with self.assertRaises(ValueError):
            LegalPage.get_for_key("unknown")

    def test_get_for_key_raises_when_row_is_missing(self):
        LegalPage._base_manager.filter(key=LegalPage.Key.IMPRESSUM).delete()

        with self.assertRaises(LegalPage.DoesNotExist):
            LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)

    def test_key_cannot_be_changed(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)
        original_key = page.key
        page.key = LegalPage.Key.DATENSCHUTZ

        with self.assertRaises(ValidationError) as raised:
            page.full_clean()
        self.assertIn("key", raised.exception.message_dict)

        with self.assertRaises(ValidationError):
            page.save()
        with self.assertRaises(ValidationError):
            LegalPage.objects.filter(pk=page.pk).update(key=LegalPage.Key.DATENSCHUTZ)
        self.assertEqual(LegalPage.objects.get(pk=page.pk).key, original_key)

    def test_delete_is_prevented(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)

        with self.assertRaises(ValidationError):
            page.delete()

        self.assertTrue(LegalPage.objects.filter(pk=page.pk).exists())

    def test_queryset_delete_is_prevented(self):
        with self.assertRaises(ValidationError):
            LegalPage.objects.all().delete()

        self.assertEqual(LegalPage.objects.count(), len(LEGAL_PAGE_KEYS))

    def test_invalid_key_is_rejected_by_validation(self):
        page = LegalPage(key="unknown")

        with self.assertRaises(ValidationError) as raised:
            page.full_clean()

        self.assertIn("key", raised.exception.message_dict)

    def test_database_rejects_invalid_and_duplicate_keys(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LegalPage.objects.bulk_create([LegalPage(key="unknown")])

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                LegalPage.objects.bulk_create(
                    [LegalPage(key=LegalPage.Key.IMPRESSUM)]
                )


class SanitizedHTMLFieldTests(TestCase):
    def test_section_body_is_sanitized_on_save(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        section.body = (
            '<p onclick="evil()">Willkommen<script>alert(1)</script>'
            "<strong>da</strong></p>"
        )
        section.save()

        section.refresh_from_db()
        self.assertEqual(section.body, "<p>Willkommen<strong>da</strong></p>")

    def test_legal_body_is_sanitized_on_save(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)
        page.body = '<p>Impressum</p><script>alert(1)</script>'
        page.save()

        page.refresh_from_db()
        self.assertEqual(page.body, "<p>Impressum</p>")


class AnnouncementTests(TestCase):
    def _create(self, **overrides):
        data = {
            "title": "Ferien",
            "body": "Wir sind vom 1. bis 10. Januar geschlossen.",
            "start_date": date(2026, 1, 1),
            "end_date": date(2026, 1, 10),
        }
        data.update(overrides)
        return Announcement.objects.create(**data)

    def test_is_active_defaults_to_true(self):
        announcement = self._create()

        self.assertTrue(announcement.is_active)
        self.assertIsNotNone(announcement.created_at)
        self.assertIsNotNone(announcement.updated_at)

    def test_equal_start_and_end_dates_are_allowed(self):
        announcement = self._create(
            start_date=date(2026, 1, 1), end_date=date(2026, 1, 1)
        )

        announcement.full_clean()

    def test_end_date_before_start_date_is_rejected_by_validation(self):
        announcement = Announcement(
            title="Ferien",
            body="Text",
            start_date=date(2026, 1, 10),
            end_date=date(2026, 1, 5),
        )

        with self.assertRaises(ValidationError) as raised:
            announcement.full_clean()

        self.assertIn("end_date", raised.exception.message_dict)
        self.assertIn(
            "Das Enddatum darf nicht vor dem Startdatum liegen.",
            raised.exception.message_dict["end_date"],
        )

    def test_database_rejects_end_date_before_start_date(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self._create(
                    start_date=date(2026, 1, 10), end_date=date(2026, 1, 5)
                )

    def test_title_and_body_are_required(self):
        announcement = Announcement(
            title="",
            body="",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 1, 10),
        )

        with self.assertRaises(ValidationError) as raised:
            announcement.full_clean()

        self.assertIn("title", raised.exception.message_dict)
        self.assertIn("body", raised.exception.message_dict)

    def test_dates_are_required(self):
        announcement = Announcement(title="Ferien", body="Text")

        with self.assertRaises(ValidationError) as raised:
            announcement.full_clean()

        self.assertIn("start_date", raised.exception.message_dict)
        self.assertIn("end_date", raised.exception.message_dict)
