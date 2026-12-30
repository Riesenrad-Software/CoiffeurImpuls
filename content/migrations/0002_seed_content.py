from django.db import migrations

SECTION_KEYS = ("title", "welcome", "hier_jetzt", "impulse", "wann_wo")
LEGAL_PAGE_KEYS = ("impressum", "datenschutz")


def seed_fixed_content(apps, schema_editor):
    """Create the stable singleton/section/legal rows with empty values.

    No editorial text, user account or password is created; the operator fills
    the rows later.
    """
    SiteSettings = apps.get_model("content", "SiteSettings")
    SectionContent = apps.get_model("content", "SectionContent")
    LegalPage = apps.get_model("content", "LegalPage")

    SiteSettings.objects.get_or_create(
        pk=1,
        defaults={
            "company_name": "",
            "street": "",
            "postal_code": "",
            "city": "",
            "phone": "",
        },
    )
    for key in SECTION_KEYS:
        SectionContent.objects.get_or_create(
            key=key,
            defaults={"heading": "", "body": "", "hours_text": ""},
        )
    for key in LEGAL_PAGE_KEYS:
        LegalPage.objects.get_or_create(
            key=key,
            defaults={"title": "", "body": ""},
        )


def remove_fixed_content(apps, schema_editor):
    SiteSettings = apps.get_model("content", "SiteSettings")
    SectionContent = apps.get_model("content", "SectionContent")
    LegalPage = apps.get_model("content", "LegalPage")

    SiteSettings.objects.filter(pk=1).delete()
    SectionContent.objects.filter(key__in=SECTION_KEYS).delete()
    LegalPage.objects.filter(key__in=LEGAL_PAGE_KEYS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_fixed_content, remove_fixed_content),
    ]
