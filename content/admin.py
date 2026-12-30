"""Technical Django Admin registrations for editorial content."""

from __future__ import annotations

from django import forms
from django.contrib import admin

from content.models import Announcement, LegalPage, SectionContent, SiteSettings
from content.sanitizers import sanitize_html


class SanitizedBodyFormMixin:
    """Normalize the rich-text ``body`` field through the shared allowlist."""

    def clean_body(self) -> str:
        return sanitize_html(self.cleaned_data.get("body", ""))


class SiteSettingsAdminForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["company_name", "street", "postal_code", "city", "phone"]


class SectionContentAdminForm(SanitizedBodyFormMixin, forms.ModelForm):
    class Meta:
        model = SectionContent
        fields = ["key", "heading", "body", "hours_text"]


class LegalPageAdminForm(SanitizedBodyFormMixin, forms.ModelForm):
    class Meta:
        model = LegalPage
        fields = ["key", "title", "body"]


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    form = SiteSettingsAdminForm
    fields = ("company_name", "street", "postal_code", "city", "phone", "updated_at")
    readonly_fields = ("updated_at",)
    list_display = (
        "company_name",
        "street",
        "postal_code",
        "city",
        "phone",
        "updated_at",
    )

    def has_add_permission(self, request) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


@admin.register(SectionContent)
class SectionContentAdmin(admin.ModelAdmin):
    form = SectionContentAdminForm
    fields = ("key", "heading", "body", "hours_text", "updated_at")
    readonly_fields = ("key", "updated_at")
    list_display = ("key", "heading", "updated_at")

    def has_add_permission(self, request) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


@admin.register(LegalPage)
class LegalPageAdmin(admin.ModelAdmin):
    form = LegalPageAdminForm
    fields = ("key", "title", "body", "updated_at")
    readonly_fields = ("key", "updated_at")
    list_display = ("key", "title", "updated_at")

    def has_add_permission(self, request) -> bool:
        return False

    def has_delete_permission(self, request, obj=None) -> bool:
        return False


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    fields = (
        "title",
        "body",
        "start_date",
        "end_date",
        "is_active",
        "created_at",
        "updated_at",
    )
    readonly_fields = ("created_at", "updated_at")
    list_display = ("title", "start_date", "end_date", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("title", "body")
