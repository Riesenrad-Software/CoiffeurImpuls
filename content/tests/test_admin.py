"""Django Admin registration, permission and form sanitization tests (A09, S05)."""

from __future__ import annotations

from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from content.admin import (
    LegalPageAdminForm,
    SectionContentAdminForm,
    SiteSettingsAdminForm,
)
from content.models import Announcement, LegalPage, SectionContent, SiteSettings


class AdminChangePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.superuser = get_user_model().objects.create_superuser(
            username="tech-admin",
            email="tech-admin@example.invalid",
            password="correct-password-for-test",
        )

    def setUp(self):
        self.client.force_login(self.superuser)

    def test_superuser_can_change_site_settings(self):
        url = reverse("admin:content_sitesettings_change", args=[1])
        self.assertEqual(self.client.get(url).status_code, 200)

        response = self.client.post(
            url,
            {
                "company_name": "Salon Test",
                "street": "Bahnhofstrasse 1",
                "postal_code": "8000",
                "city": "Zürich",
                "phone": "044 123 45 67",
            },
        )

        self.assertEqual(response.status_code, 302)
        settings_obj = SiteSettings.objects.get(pk=1)
        self.assertEqual(settings_obj.company_name, "Salon Test")
        self.assertEqual(settings_obj.phone, "044 123 45 67")

    def test_site_settings_cannot_be_added_or_deleted(self):
        add_url = reverse("admin:content_sitesettings_add")
        delete_url = reverse("admin:content_sitesettings_delete", args=[1])

        self.assertEqual(self.client.get(add_url).status_code, 403)
        self.assertEqual(self.client.get(delete_url).status_code, 403)
        self.assertEqual(SiteSettings.objects.count(), 1)

    def test_site_settings_rejects_invalid_phone_with_german_error(self):
        url = reverse("admin:content_sitesettings_change", args=[1])

        response = self.client.post(
            url,
            {
                "company_name": "Salon Test",
                "street": "",
                "postal_code": "",
                "city": "",
                "phone": "keine Nummer",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Bitte geben Sie eine gültige Telefonnummer ein.")
        self.assertEqual(SiteSettings.get_solo().phone, "")

    def test_superuser_can_change_section_content_and_body_is_sanitized(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        url = reverse("admin:content_sectioncontent_change", args=[section.pk])
        self.assertEqual(self.client.get(url).status_code, 200)

        response = self.client.post(
            url,
            {
                "heading": "Willkommen",
                "body": (
                    '<p onclick="evil()">Hallo<script>alert(1)</script>'
                    "<strong>Welt</strong></p>"
                ),
                "hours_text": "",
            },
        )

        self.assertEqual(response.status_code, 302)
        section.refresh_from_db()
        self.assertEqual(section.heading, "Willkommen")
        self.assertEqual(section.body, "<p>Hallo<strong>Welt</strong></p>")

    def test_section_content_cannot_be_added_or_deleted(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)

        self.assertEqual(
            self.client.get(reverse("admin:content_sectioncontent_add")).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                reverse("admin:content_sectioncontent_delete", args=[section.pk])
            ).status_code,
            403,
        )

    def test_superuser_can_change_legal_page_and_body_is_sanitized(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)
        url = reverse("admin:content_legalpage_change", args=[page.pk])
        self.assertEqual(self.client.get(url).status_code, 200)

        response = self.client.post(
            url,
            {
                "title": "Impressum",
                "body": '<p>Angaben</p><script>alert(1)</script>',
            },
        )

        self.assertEqual(response.status_code, 302)
        page.refresh_from_db()
        self.assertEqual(page.title, "Impressum")
        self.assertEqual(page.body, "<p>Angaben</p>")

    def test_legal_page_cannot_be_added_or_deleted(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)

        self.assertEqual(
            self.client.get(reverse("admin:content_legalpage_add")).status_code, 403
        )
        self.assertEqual(
            self.client.get(
                reverse("admin:content_legalpage_delete", args=[page.pk])
            ).status_code,
            403,
        )

    def test_superuser_can_create_announcement(self):
        url = reverse("admin:content_announcement_add")

        response = self.client.post(
            url,
            {
                "title": "Ferien",
                "body": "Wir sind geschlossen.",
                "start_date": "10.01.2026",
                "end_date": "20.01.2026",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)
        announcement = Announcement.objects.get(title="Ferien")
        self.assertEqual(announcement.start_date, date(2026, 1, 10))
        self.assertEqual(announcement.end_date, date(2026, 1, 20))
        self.assertTrue(announcement.is_active)

    def test_invalid_announcement_date_range_is_rejected_with_german_error(self):
        url = reverse("admin:content_announcement_add")
        before = Announcement.objects.count()

        response = self.client.post(
            url,
            {
                "title": "Ferien",
                "body": "Wir sind geschlossen.",
                "start_date": "20.01.2026",
                "end_date": "10.01.2026",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Das Enddatum darf nicht vor dem Startdatum liegen.")
        self.assertEqual(Announcement.objects.count(), before)

    def test_superuser_can_delete_announcement(self):
        announcement = Announcement.objects.create(
            title="Ferien",
            body="Text",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 1, 10),
        )
        url = reverse("admin:content_announcement_delete", args=[announcement.pk])

        response = self.client.post(url, {"post": "yes"})

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Announcement.objects.filter(pk=announcement.pk).exists())

    def test_anonymous_user_is_redirected_to_admin_login(self):
        self.client.logout()
        url = reverse(
            "admin:content_sectioncontent_change",
            args=[SectionContent.get_for_key(SectionContent.Key.WELCOME).pk],
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_non_staff_user_cannot_access_content_admin(self):
        user = get_user_model().objects.create_user(
            username="editor",
            password="correct-password-for-test",
        )
        self.client.force_login(user)
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        url = reverse("admin:content_sectioncontent_change", args=[section.pk])

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)


class AdminFormSanitizerTests(TestCase):
    def test_section_content_admin_form_cleans_body(self):
        section = SectionContent.get_for_key(SectionContent.Key.WELCOME)
        form = SectionContentAdminForm(
            data={
                "key": section.key,
                "heading": "Willkommen",
                "body": '<p>Hallo<script>alert(1)</script><strong>Welt</strong></p>',
                "hours_text": "",
            },
            instance=section,
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["body"], "<p>Hallo<strong>Welt</strong></p>")

    def test_legal_page_admin_form_cleans_body(self):
        page = LegalPage.get_for_key(LegalPage.Key.IMPRESSUM)
        form = LegalPageAdminForm(
            data={
                "key": page.key,
                "title": "Impressum",
                "body": '<p>Text</p><iframe src="https://evil.invalid"></iframe>',
            },
            instance=page,
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["body"], "<p>Text</p>")

    def test_site_settings_admin_form_validates_phone(self):
        form = SiteSettingsAdminForm(
            data={
                "company_name": "Salon Test",
                "street": "",
                "postal_code": "",
                "city": "",
                "phone": "keine Nummer",
            },
            instance=SiteSettings.get_solo(),
        )

        self.assertFalse(form.is_valid())
        self.assertIn(
            "Bitte geben Sie eine gültige Telefonnummer ein.",
            form.errors["phone"],
        )
