# CoiffeurImpuls – Technical Architecture

**Status:** Proposal for Product Owner review, no implementation started
**Date:** 2026-12-28
**Authoritative requirements:** [`docs/REQUIREMENTS.md`](REQUIREMENTS.md) (German, unchanged)
**License:** AGPL-3.0 (repository `LICENSE`)

This document proposes the technical architecture for the new CoiffeurImpuls website. It is a
planning document: it contains no application code and does not prescribe a hosting provider.
Functional requirements come from `REQUIREMENTS.md`; where this document sets technical defaults
within the requirements' latitude (upload limits, URL names, model fields, dependency versions),
those defaults are identified as decisions or open questions.

---

## 0. Context, scope and assumptions

### 0.1 Project context at time of writing

| Item | Value |
|---|---|
| Registered project ID | `coiffeurimpuls` |
| Repository | https://github.com/riesenrad-software/coiffeurimpuls |
| Base branch | `main` |
| Planning branch | `openclaw/coiffeurimpuls-architecture-roadmap-029bab` |
| Checked-out commit | `e494788425769a44a81fd670192361580c4bba4e` |
| Worktree | Dedicated sandboxed worktree, clean |
| Requirements | `docs/REQUIREMENTS.md`, version 1.0, read in full |

The repository currently contains only the requirements, license, README and repository
scaffolding. There is no application code and no `AGENTS.md` in the repository. The architecture
below therefore starts from a clean Django project.

### 0.2 Scope

In scope: the public one-pager, legal pages, custom editor dashboard, technical Django Admin,
content models, image pipeline and protected delivery, gallery, time-based announcements,
authentication/authorization, Tailwind build, tests, documentation, deployment guidance and
manual backup/restore guidance.

Out of scope, per `REQUIREMENTS.md` section 13: booking, shop, payments, price lists, customer
accounts, contact forms, newsletters, multilingual support, page builder, draft workflows,
automatic open/closed calculation, analytics/tracking, embedded third-party maps, consent
management, automated backups, hosting provider selection, automatic production deployment,
native apps.

### 0.3 Assumptions

These are explicit starting assumptions for review. Consequential ones are repeated in
section 19.

1. The production deployment will run one Django process group against one persistent SQLite
   database and one persistent private media directory. No horizontal scaling requirement is
   known.
2. There is one editorial role (the operator) and one technical-administrator role. Multiple
   accounts can be created, but no self-service registration exists.
3. The public site and dashboard use Swiss Standard German (`de-CH` wording and Swiss number/
   date conventions). UI strings are authored by the project, not supplied by a translation
   provider.
4. The target is a modern evergreen browser set (current Chrome, Firefox, Safari, Edge). No
   legacy browser support is required.
5. "Updated at" timestamps and Django's standard auth tables are sufficient audit information;
   no separate editorial version history is required.
6. The operator's originals remain outside the application. The application stores its own
   sanitized master and derivative files; it does not need to preserve the uploaded raw file.
7. The site's existing logo and brand colours will be supplied, with publication rights, before
   frontend visual implementation. The architecture uses neutral design tokens until then.
8. No email is sent by the application. Password resets are performed by a technical
   administrator in Django Admin.

---

## 1. System overview

### 1.1 Driving constraints

The system is deliberately small. The important forces are:

- **Editorial autonomy without deployment.** The operator edits texts, contact data, hours,
  central images, gallery images, announcements and legal pages in a German dashboard. Saving
  publishes directly (A04).
- **No public direct access to unpublished media.** Uploads must never be reachable through a
  static media URL just because a file exists (G06, S08). Every public image request has to be
  authorized against publication state.
- **Low operating cost and low dependency count.** SQLite, server-rendered Django templates,
  locally built Tailwind, and very little JavaScript (NF06, NF10).
- **Reproducible and secure by construction.** Secrets and media are outside Git; rich text is
  sanitized server-side; uploads are re-encoded; permissions are enforced on every mutation
  (S01–S12).
- **Hosting independence.** Nothing in the application assumes a particular provider; only
  filesystem, process and environment conventions are required (NF11).

### 1.2 Component diagram

```mermaid
flowchart LR
  subgraph Client["Browser"]
    PublicUI["Public one-pager<br/>Django templates + minimal JS"]
    DashUI["Editor dashboard<br/>Django templates + minimal JS"]
    AdminUI["Django Admin<br/>technical administration"]
  end

  subgraph Edge["Edge process (hosting-dependent)"]
    Proxy["Reverse proxy / WSGI server<br/>TLS, static files, host checks"]
  end

  subgraph App["Django application"]
    PublicViews["content public views<br/>one-pager, legal pages, SEO, redirects"]
    DashViews["dashboard views and forms<br/>editor-only UI"]
    Auth["accounts<br/>Django Auth, login throttle"]
    MediaSvc["media service<br/>validation, re-encoding, variants"]
    MediaViews["media views<br/>public delivery and staff preview"]
    Gallery["gallery<br/>ordering and publication queue"]
    Admin["Django Admin registrations"]
    ORM["Django ORM"]
    Templates["Django Templates<br/>shared renderer"]
  end

  subgraph Data["Persistent data"]
    DB[("SQLite database<br/>content, auth, metadata")]
    PrivateMedia[("Private media directory<br/>master images + variants")]
  end

  subgraph Build["Build-time only"]
    Tailwind["Tailwind CSS CLI<br/>Node, local build"]
    Static["Collected static files<br/>CSS, small JS"]
  end

  PublicUI --> Proxy
  DashUI --> Proxy
  AdminUI --> Proxy
  Proxy --> PublicViews
  Proxy --> DashViews
  Proxy --> MediaViews
  Proxy -->|"/admin/, /static/"| Admin
  Proxy -->|"/static/"| Static

  PublicViews --> Templates
  DashViews --> Templates
  DashViews --> Auth
  DashViews --> MediaSvc
  DashViews --> Gallery
  PublicViews --> ORM
  DashViews --> ORM
  Gallery --> ORM
  MediaSvc --> ORM
  MediaSvc --> PrivateMedia
  MediaViews --> ORM
  MediaViews --> PrivateMedia
  Admin --> Auth
  Admin --> ORM
  Auth --> ORM

  Tailwind --> Static
  PrivateMedia -. "not mapped to a public static URL" .-> Proxy
```

The configuration explicitly does **not** map `PRIVATE_MEDIA_ROOT` to a public web-server path.
Public image bytes leave the system only through `media` views, which check publication state
before reading a file. Static files (CSS/JS) are separate and may be served directly by the
reverse proxy.

### 1.3 Primary request flows

1. **Public page request.** The one-pager view fetches the singleton site settings, the fixed
   section records, active announcements and published gallery items in a small number of
   queries, then renders one server-side template. There is no API call and no client-side data
   fetching.
2. **Editor request.** Authentication and a required permission are checked on every dashboard
   view, including mutation endpoints. Forms save through shared model/service code; successful
   saves redirect back with a German success message. "Publish" is the normal save.
3. **Image upload.** A form upload is validated (size, type, decodability, dimensions), decoded
   and re-encoded, stripped of unnecessary metadata, resized into variants, stored privately, and
   only then linked to a gallery item or site image slot. A gallery item starts hidden unless the
   editor explicitly publishes it.
4. **Image delivery.** An anonymous request to `/medien/<public_id>/<variant>/` looks up the
   asset and checks whether it is currently public (published gallery item or referenced site
   image slot). Non-public, missing or invalid asset requests return 404. Staff preview uses a
   separate login-protected route and never makes the asset public.
5. **Announcement display.** Date filtering happens at request time in `Europe/Zurich`,
   inclusive of both start and end dates. No scheduler or background worker exists.

### 1.4 Boundaries

Trusted: server-side Django code, templates, database and private filesystem. Untrusted: all
browser input, uploaded files, rich-text HTML, URL parameters, and any content arriving through
Django Admin. The public site has no write endpoints except the login form. External services
are not called at page render time. The optional directions link is a normal outbound link that
is only contacted after a visitor clicks it, never an embedded map (F08, NF05).

---

## 2. Technology stack and justification

### 2.1 Proposed versions

Exact patch versions are pinned in `requirements.txt` and `package-lock.json` when the
implementation starts; the versions below define the supported major/minor line.

| Component | Proposed version | Notes |
|---|---|---|
| Python | 3.13.x | Supported by Django 5.2 LTS; current sandbox has 3.13.5 |
| Django | 5.2 LTS (latest 5.2.x patch) | Supported LTS; choose patch at implementation start |
| SQLite | Python's bundled SQLite (3.46 in current sandbox) | Preferred by requirements 10.2 |
| Django Templates | Django built-in | Server-side rendering only |
| Tailwind CSS | 4.x via official `@tailwindcss/cli` | Built locally; no CDN, no external fonts |
| Node.js | 22 LTS (build/dev and CI only) | Needed only to build Tailwind; not a runtime dependency |
| Pillow | Current stable 11.x line (pin exact) | Decode, validate, re-encode, resize images |
| nh3 | Current stable 0.2.x line (pin exact) | Server-side HTML sanitizer, maintained |
| Django Auth | Built-in | Login, sessions, groups, permissions, admin |
| Database cache | Django's `DatabaseCache` backend | Login throttling counters; no Redis |
| WSGI server | Host-provided, or Gunicorn in the reference deployment | Not tied to a provider |
| Tests | Django's built-in test runner | No test framework dependency |
| CI | GitHub Actions | Public repository; per-PR checks |
| License | AGPL-3.0 | Existing `LICENSE` |

**Language configuration.** All project-authored UI strings use Swiss Standard German
spelling (`ss` rather than `ß`), with Swiss date, number and telephone conventions. Django is
configured with `LANGUAGE_CODE = "de"` (using Django's German catalogs) and
`TIME_ZONE = "Europe/Zurich"`; dates in the dashboard use explicit `d.m.Y` display formats.
The architecture does not rely on a separate `de-ch` Django translation catalog being
available. Technical identifiers and code comments remain English.

### 2.2 Why this stack

- **Django 5.2 LTS** provides the required auth, admin, ORM, template engine, CSRF protection,
  security middleware and migration system in one supported package. It is the specified
  framework and an LTS release.
- **Python 3.13** is supported by Django 5.2 and matches the available sandbox. Choosing a
  current, supported Python reduces the window in which runtime upgrades are forced.
- **Django Templates** are sufficient for a fixed one-pager. They avoid a JavaScript framework,
  a client-side router, a REST API and a separate build pipeline for UI state.
- **SQLite** is explicitly preferred for the expected scale. The site has low write concurrency
  and a single editorial user. SQLite also makes manual, file-based backup simple. The
  architecture isolates database access behind Django ORM and settings so a later move to
  PostgreSQL remains possible without redesign, but no such move is planned.
- **Tailwind CSS 4** supplies utility classes, responsive design and a small production CSS
  file. Tailwind is built locally and its output is committed, so production does not need Node
  and the runtime does not depend on a CDN.
- **Pillow** is the standard Python image library. It provides format detection, pixel limits,
  EXIF orientation, resizing and safe re-encoding. Alternative image-processing services would
  add cost or external dependencies.
- **nh3** is a small, maintained allowlist sanitizer. It is used at the server write boundary,
  where HTML becomes trusted. The alternative `bleach` is not actively maintained; a
  hand-written sanitizer would be a security liability.
- **Minimal JavaScript** is limited to the rich-text toolbar, the gallery lightbox and the
  drag-and-drop enhancement for ordering. Buttons provide a no-drag alternative. No JS
  framework, bundler or client state library is introduced.
- **Django Auth** gives password hashing, session management, groups and permissions without a
  custom account system. The operator is an ordinary non-staff user in an editor group.

### 2.3 Alternatives considered and rejected

| Alternative | Why not chosen |
|---|---|
| Django REST Framework / JSON API | No separate client; server-rendered pages need no API. Adds a dependency and attack surface. |
| React/Vue/Svelte frontend | Against the minimal-JS, no-framework constraint; unnecessary for fixed sections. |
| Wagtail or another CMS | Requirements explicitly want a small custom dashboard, not a general page builder. A CMS adds a large dependency and editorial concepts not requested. |
| Django CMS / Mezzanine | Same: over-sized, page-tree features outside scope. |
| PostgreSQL | Better concurrency, but not needed at the expected scale and complicates simple manual backup and low-cost hosting. Revisit only if concurrency or hosting requires it. |
| Public `MEDIA_ROOT` served by the web server | Fails G06/S08: hidden and deleted files would remain reachable by URL. Rejected. |
| Signed expiring image URLs | Does not solve browser/proxy caching and makes links non-stable; still needed authorization checks. More complexity for no benefit at this scale. |
| CDN image service | External dependency, cost and privacy questions; contradicts minimal dependencies and hosting neutrality. |
| Rich-text library (Quill, TinyMCE, CKEditor) | Adds JavaScript/CSS assets, configuration, licensing and update surface. The required feature set is narrow; a small contenteditable toolbar plus strict server sanitization is sufficient. See section 8. |
| `django-axes` or `django-ratelimit` | Could be used for login throttling, but a small database-cache-backed throttle avoids an extra auth dependency. Re-evaluate if requirements expand. |
| Markdown authoring instead of rich text | Safer/simpler to sanitize, but the requirement calls for a limited rich-text editor and the operator should not need markup knowledge. |
| File-based SQLite backup automation | Explicitly out of scope (manual only, section 12). |

### 2.4 Dependency policy

Only dependencies that directly implement a required capability are allowed: Django, Pillow,
nh3, and build-time Tailwind/Node. A new runtime dependency needs Product Owner approval and a
written reason. Security fixes and LTS patch updates are handled as maintenance, not feature
work.

---

## 3. Repository and Django app structure

### 3.1 Proposed repository layout

```text
.
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── dev.py
│   │   ├── test.py
│   │   └── prod.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py                 # generated, unused by default
├── accounts/                   # login/logout, throttle, editor group
├── content/                    # site settings, fixed sections, legal pages, announcements,
│                               # public views, template tags, sitemap, robots, redirects
│   ├── models.py
│   ├── views.py
│   ├── forms.py                # shared model forms where appropriate
│   ├── services.py             # announcement selection, phone/directions helpers
│   ├── templatetags/
│   ├── migrations/
│   └── tests/
├── media/                      # MediaAsset, ImageVariant, SiteImage, image processing,
│                               # public/staff delivery views
│   ├── models.py
│   ├── services.py
│   ├── storage.py
│   ├── views.py
│   ├── migrations/
│   └── tests/
├── gallery/                    # GalleryItem, ordering, gallery services
│   ├── models.py
│   ├── services.py
│   ├── migrations/
│   └── tests/
├── dashboard/                  # editor-only views, forms, URLs, templates
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── tests/
├── templates/
│   ├── base.html
│   ├── content/
│   ├── dashboard/
│   ├── accounts/
│   └── partials/
├── static/
│   ├── css/app.css             # generated, committed
│   └── js/                     # small plain JS files
├── assets/
│   └── css/input.css           # Tailwind source and design tokens
├── docs/
├── requirements.txt
├── requirements-dev.txt
├── package.json
├── package-lock.json
├── manage.py
├── .env.example
├── README.md
└── LICENSE
```

The generated `config/asgi.py` may be left as Django's default; the proposed deployment uses
WSGI. If the generated file causes no harm it can remain; otherwise it is omitted.

### 3.2 App responsibilities

| App | Responsibility | Explicitly not responsible for |
|---|---|---|
| `config` | Settings, root URL configuration, environment parsing, WSGI entry point | Business rules |
| `accounts` | Login, logout, login-failure throttling, creation/update of the `Redaktion` group and its permissions, auth templates | Editorial content |
| `content` | `SiteSettings`, `SectionContent`, `LegalPage`, `Announcement`; public one-pager and legal views; announcement date selection; contact/phone/directions helpers; sitemap, robots, legacy redirects | Image byte processing, gallery ordering |
| `media` | `MediaAsset`, `ImageVariant`, `SiteImage`; upload validation and transformation; private storage; public delivery and staff preview views; publication policy | Gallery ordering/UI |
| `gallery` | `GalleryItem`; published-item selection; ordering service; deletion orchestration | Image encoding internals |
| `dashboard` | Editor-facing forms, views, URLs, templates, navigation and German messages | Models and shared domain logic (calls domain services) |

Domain logic lives in the owning app, not in templates or duplicated in the dashboard and
Django Admin. `dashboard` has no models. Public views in `content` do not write data. This
supports NF06 (understandable Django structure) and the shared-model requirement in 10.2.

### 3.3 URL outline

| URL | Purpose | Access |
|---|---|---|
| `/` | Public one-pager | Public |
| `/impressum/` | Legal notice | Public |
| `/datenschutz/` | Privacy statement | Public |
| `/medien/<uuid:public_id>/<slug:variant>/` | Authorized public image delivery | Public, policy checked per request |
| `/dashboard/` | Dashboard home | Editor permission |
| `/dashboard/<section>/` | Section editor (e.g. `willkommen`, `hier-jetzt`, `impulse`, `wann-wo`, `kontakt`, `rechtliches`) | Editor permission |
| `/dashboard/galerie/...` | Gallery management and reorder | Editor permission |
| `/dashboard/medien/<uuid>/<variant>/` | Staff-only image preview | Editor permission |
| `/anmelden/` | Login form | Anonymous |
| `/abmelden/` | POST logout | Authenticated |
| `/admin/` | Standard Django Admin | `is_staff` / superuser |
| `/willkommen`, `/hier-jetzt`, `/wann-wo`, `/impulse` | 301 redirects to anchors | Public |
| `/sitemap.xml`, `/robots.txt` | SEO | Public |

URL names are implementation details; section anchors and redirects are covered in section 5.
`/impressum` (without slash) is handled by Django's normal slash handling to `/impressum/`; the
legacy redirect table in 8.1 therefore resolves to the same legal page.

### 3.4 Template organization

- `base.html`: doctype, language, meta, skip link, stylesheet, minimal scripts, header/footer
  structure where appropriate.
- `content/home.html`: the one-pager sections in fixed order, including partials for gallery
  and announcements.
- `content/legal_page.html`: legal page layout.
- `dashboard/base.html`: editor navigation, messages, logout form, noindex header.
- One form template per editable area, or shared form partials for consistent error rendering.
- Partials for the rich-text widget, image card, status badge and gallery lightbox.
- All displayed labels in Swiss Standard German. Technical identifiers, template names and
  comments remain English.

Template context is built explicitly in views rather than exposing arbitrary model objects.
Global site settings are supplied by a context processor so header/footer/contact usages stay
consistent (C03), but the processor does not perform image policy checks.

---

## 4. Data models and relationships

### 4.1 ER diagram

```mermaid
erDiagram
  SITE_SETTINGS {
    int id PK
    string company_name
    string street
    string postal_code
    string city
    string phone
    datetime updated_at
  }

  SECTION_CONTENT {
    int id PK
    string key UK "title|welcome|hier_jetzt|impulse|wann_wo"
    string heading
    text body "sanitized HTML"
    text hours_text
    datetime updated_at
  }

  LEGAL_PAGE {
    int id PK
    string key UK "impressum|datenschutz"
    string title
    text body "sanitized HTML"
    datetime updated_at
  }

  ANNOUNCEMENT {
    int id PK
    string title
    text body "plain text"
    date start_date
    date end_date
    bool is_active
    datetime created_at
    datetime updated_at
  }

  MEDIA_ASSET {
    int id PK
    uuid public_id UK
    string master_file
    int width
    int height
    int byte_size
    string content_type
    datetime created_at
  }

  IMAGE_VARIANT {
    int id PK
    int asset_id FK
    string size "thumb|medium|large"
    string file
    int width
    int height
    int byte_size
  }

  GALLERY_ITEM {
    int id PK
    int asset_id FK
    int sort_order
    bool is_published
    string alt_text
    bool is_decorative
    datetime created_at
    datetime updated_at
  }

  SITE_IMAGE {
    int id PK
    int asset_id FK
    string slot UK "title|salon|portrait"
    string alt_text
    bool is_decorative
    datetime updated_at
  }

  MEDIA_ASSET ||--|{ IMAGE_VARIANT : "has variants"
  MEDIA_ASSET ||--o| GALLERY_ITEM : "gallery use"
  MEDIA_ASSET ||--o| SITE_IMAGE : "site image use"
```

Django's standard `auth_user`, `auth_group`, `auth_permission` and join tables are also used.
The `Redaktion` group receives content/media/gallery model permissions. No custom user model is
needed.

### 4.2 Model details

#### `content.SiteSettings` (singleton)

One row, always accessed through a `get_solo()` helper and enforced by a fixed primary key and
validation. Fields:

| Field | Type | Notes |
|---|---|---|
| `company_name` | `CharField(max_length=120)` | Central header/footer name |
| `street` | `CharField(max_length=120)` | Address line 1 |
| `postal_code` | `CharField(max_length=20)` | Swiss postal code |
| `city` | `CharField(max_length=120)` | |
| `phone` | `CharField(max_length=40)` | Display text; a service derives a `tel:` URI |
| `updated_at` | `DateTimeField(auto_now=True)` | |

No separate `phone_link` field is stored: C03 requires a single central phone value and a valid
phone link after a change. `content.services.phone_href()` strips formatting and converts a
leading Swiss `0` to `+41`; if the value already starts with `+`, it is preserved and only
whitespace/punctuation are removed. Invalid/empty values produce no link rather than a broken
one. A model validator warns on obviously non-phone input, and the form shows a German error.

Directions are derived from the same address fields. No Google key, geocoding call or embedded
map is used. The external destination URL is built at render time with URL encoding and an
optional configured provider template; the default is Google Maps' directions URL. This is a
normal link, contacted only on click.

#### `content.SectionContent`

One row per fixed section key. There is no arbitrary page creation.

| Field | Type | Notes |
|---|---|---|
| `key` | `CharField(choices, unique=True)` | `title`, `welcome`, `hier_jetzt`, `impulse`, `wann_wo` |
| `heading` | `CharField(max_length=200, blank=True)` | Editable section heading |
| `body` | `SanitizedHTMLField(blank=True)` | Limited rich text; directions text for `wann_wo` |
| `hours_text` | `TextField(blank=True)` | Only used by `wann_wo`; multiline, stored verbatim |
| `updated_at` | `DateTimeField(auto_now=True)` | |

Section-specific fields are intentionally few. The dashboard form for each section shows only
the fields relevant to that key. The `hours_text` line breaks are preserved on output using CSS
`white-space: pre-line` or `<br>` rendering with escaping; line breaks never become raw HTML.

The `title` section covers the optional title-area heading/text. `impulse` uses `body` as the
optional introductory text; its gallery is in `GalleryItem`. `wann_wo` uses `hours_text` for the
multiline opening hours and `body` for the directions description.

#### `content.LegalPage`

One row per legal key (`impressum`, `datenschutz`), with `title` and `SanitizedHTMLField` body.
The operator can edit both. Legal content is not generated or legally reviewed by the
application (C06).

#### `content.Announcement`

| Field | Type | Notes |
|---|---|---|
| `title` | `CharField(max_length=200)` | |
| `body` | `TextField` | Plain text, line breaks preserved safely |
| `start_date` | `DateField` | Inclusive, interpreted in `Europe/Zurich` |
| `end_date` | `DateField` | Inclusive; must be `>= start_date` |
| `is_active` | `BooleanField(default=True)` | M04 manual switch |
| timestamps | | `created_at`, `updated_at` |

A database `CheckConstraint` enforces `end_date >= start_date`, in addition to form/model
validation so an editor gets a German error. Announcement selection is a query-time service:
`is_active=True` and `start_date <= localdate() <= end_date`, ordered by `start_date`, then
`id`. No cron job is needed. The body is plain text because section 7 asks for title and text;
using the rich-text field here would expand the editor surface without a requirement. See
section 11 and open questions.

#### `media.MediaAsset`

| Field | Type | Notes |
|---|---|---|
| `id` | `BigAutoField` | Internal integer key |
| `public_id` | `UUIDField(default=uuid4, unique=True)` | Used in public URLs; not a security control |
| `master_file` | private `FileField` | Sanitized, re-encoded master; not the original upload |
| `width`, `height` | `PositiveIntegerField` | Master dimensions |
| `byte_size` | `PositiveIntegerField` | Master size |
| `content_type` | `CharField` | Always `image/webp` after processing |
| `created_at` | `DateTimeField` | |

File paths are generated (`masters/YYYY/MM/<uuid>.webp`); the uploaded filename is never used
as a path component. The private storage backend's `url()` raises an error, so accidental use
of `{{ asset.master_file.url }}` fails instead of producing a public link.

#### `media.ImageVariant`

Belongs to one asset; unique on `(asset, size)`. Sizes: `thumb` (max 480 px long edge), `medium`
(max 1024 px), `large` (max 1920 px), never upscaled. Files are WebP, stored alongside the
master under the same private root. `width`, `height` and `byte_size` are stored for template
`width`/`height` attributes and `srcset` generation. A missing variant is a server-side error;
public views return 404 rather than 500 for missing files (S09).

#### `gallery.GalleryItem`

| Field | Type | Notes |
|---|---|---|
| `asset` | `OneToOneField(MediaAsset, on_delete=PROTECT)` | One gallery item per processed asset; deletion orchestrated by service |
| `sort_order` | `PositiveIntegerField(default=0)` | Lower first; ties broken by `id` |
| `is_published` | `BooleanField(default=False)` | Explicit publication; G11 |
| `alt_text` | `CharField(max_length=255, blank=True)` | Required unless decorative |
| `is_decorative` | `BooleanField(default=False)` | Renders `alt=""` |
| timestamps | | |

Ordering is over all gallery items (including hidden), so unhiding an item restores its
position. Public selection filters `is_published=True` and orders by `sort_order, id`.

#### `media.SiteImage`

Rows for the three central slots: `title`, `salon`, `portrait`. Each row has a nullable
`asset` FK, `alt_text`, `is_decorative`, and a unique `slot`. If no asset is present, the public
section shows an intentional placeholder/omits the image without a broken URL. A saved site
image is public immediately, as required by C05/A04. Publication policy for site images is
"referenced by a `SiteImage` row"; there is no separate hidden state for central images.

### 4.3 Publication and reference rules

A `MediaAsset` is publicly servable if and only if:

- a `GalleryItem` for it has `is_published=True`, **or**
- a `SiteImage` row references it.

This keeps publication state in one place for gallery images and makes replaced site images
unreachable as soon as the slot points to the new asset. A gallery item being hidden never
deletes the asset; its staff preview still works. Deleting a gallery item or replacing a site
image runs through `media.services` and removes the asset's master, variants and any orphaned
row after commit. `PROTECT` on asset references prevents accidental cascade loss if a shared
reference is ever created by a future change.

`GALLERY_ITEM.asset` and `SITE_IMAGE.asset` are intended to be unshared in normal operation:
each upload creates a new asset. The service refuses to assign an asset that is already
referenced by another consumer, making the policy easy to reason about. This is an internal
constraint, not a public feature. If reused assets become useful later, the policy function is
the single place to change.

### 4.4 Singleton and seed strategy

`SiteSettings`, the section records, legal pages and the three `SiteImage` slots need stable
rows before first render. A data migration creates them with empty/neutral values and the
fixed keys; it creates no user accounts and no default passwords (S06). The dashboard and
Django Admin edit these rows rather than creating arbitrary ones. The `get_solo()` helper
returns/creates defensive fallbacks for tests and early setup, but production data always has
the rows.

Headings and body text are not seeded with invented salon claims. Empty values render as
intentionally blank sections/placeholders until the operator supplies approved content. This
avoids shipping unapproved editorial or legal text; placeholders are clearly identifiable in
the dashboard.

### 4.5 Timestamps and ordering

`updated_at` is available for sitemap `lastmod` and internal inspection. It is not an audit
trail. No content versioning is implemented (out of scope). All dates use `Europe/Zurich`;
database timestamps are stored in UTC as Django's standard behavior.

---

## 5. Public website architecture

### 5.1 Route and section structure

The public site is one page at `/` plus two standalone legal pages. The one-pager always
contains the same fixed sections, in this order:

| Anchor | Section | Content source |
|---|---|---|
| top | Header with logo/name, navigation, phone, address | `SiteSettings` |
| `#start` | Hero/title image and direct phone contact | `SectionContent(title)`, `SiteImage(title)` |
| `#mitteilungen` | Current announcements, omitted when none | `Announcement` query |
| `#willkommen` | Welcome, philosophy, portrait | `SectionContent(welcome)`, `SiteImage(portrait)` |
| `#hier-jetzt` | Services, styling, consultation, salon photo | `SectionContent(hier_jetzt)`, `SiteImage(salon)` |
| `#impulse` | Heading, optional intro, photo gallery | `SectionContent(impulse)`, `GalleryItem` |
| `#wann-wo` | Hours, address, phone, directions description/link | `SectionContent(wann_wo)`, `SiteSettings` |
| `#fuss` | Footer with legal links, contact | `SiteSettings`, fixed links |

Section IDs match the legacy redirects in `REQUIREMENTS.md` 8.1. The navigation links use these
IDs, and the dashboard's "view public page" links use the same anchors (A07). The home view
collects data once and passes it explicitly to the template. No generic page tree, no
configurable menu, no client-side routing.

The legal pages `/impressum/` and `/datenschutz/` use `LegalPage` rows. Their titles and bodies
are editable; the surrounding chrome and navigation are fixed.

### 5.2 Contact consistency

The header, hero CTA, footer and Wann & Wo section all read the same `SiteSettings` object.
There is no per-section copy of phone, company name or address. A phone link is rendered as
`tel:<href>` only when the derived href is non-empty. Address display is derived from
`street`, `postal_code`, `city`. The map/directions link uses the same address (never a
separately hard-coded coordinate), so editing the address updates all intended content.

The hero includes a visible phone CTA using the telephony link, not a form. No booking form or
contact form exists. A business email may appear in legal text; it is not promoted as an
alternative to phone booking.

### 5.3 Announcements and gallery integration

- The announcements container is rendered only when the active-date query returns at least one
  item. There is no empty wrapper (F09).
- The gallery lists only published items in stored order. If none are published, the section
  remains structurally valid and shows no broken image; the heading/intro can still render.
- Images in the gallery use `srcset` over available variants, `sizes` appropriate to the grid,
  intrinsic `width`/`height`, `loading="lazy"` for items below the fold and `decoding="async"`.
  The first visible image may be eager if it is in the viewport; this is tuned during design.
- The lightbox opens a `large` variant only after activation, so the initial page does not
  download 50 large images. The layout has fixed grid/aspect boxes, so opening the dialog does
  not shift the underlying page. See section 10.

### 5.4 SEO, robots and legacy URLs

- `title` and meta description are rendered from site/section content without requiring a new
  editorial field. The meta description is derived from the title/welcome text with HTML
  stripped and truncated; pages have canonical links, Open Graph basics and semantic
  headings. Section headings are `h2` (one `h1` for the site title/first heading as designed).
- `sitemap.xml` lists `/`, `/impressum/` and `/datenschutz/` with `lastmod` from the relevant
  `updated_at` values. `robots.txt` disallows `/dashboard/` and `/admin/` and points at the
  sitemap. Private/admin responses also carry `X-Robots-Tag: noindex, nofollow`.
- The legacy paths from 8.1 are permanent 301 redirects:
  `/willkommen` → `/#willkommen`, `/hier-jetzt` → `/#hier-jetzt`, `/wann-wo` → `/#wann-wo`,
  `/impulse` → `/#impulse`, `/impressum` → the legal page. Both with and without a trailing
  slash is handled explicitly because old links may omit the slash. Tests assert status 301 and
  exact `Location`. The new `/datenschutz/` gets its own URL, as required.
- No tracking pixels, analytics, embedded maps, externally loaded fonts or third-party scripts
  (NF05). The directions interaction is an `<a href>` to an external map, only loaded after a
  click; the privacy page must disclose that external navigation.

### 5.5 Error and empty states

- Missing/empty section text renders safely without exceptions. Broken image paths are not
  emitted; if an expected file is missing at delivery time, the media view returns 404.
- Unknown routes return the standard Django 404 page, without debug details.
- The public 500 template exposes no exception details or settings (S09); logging captures
  server-side diagnostics.
- Legal pages are required routes and are accessible from the footer; they are not generated
  from arbitrary URLs.

### 5.6 The two public legal pages

`/impressum/` and `/datenschutz/` have fixed templates, a back link to `/`, and the current
site name/contact from `SiteSettings` only where appropriate. The body is editable rich text.
The operator is responsible for legal wording; the application does not generate a privacy
policy or legal advice. Content placeholders are marked in the dashboard until approved.

---

## 6. Administration dashboard architecture

### 6.1 Purpose and navigation

The dashboard is a purpose-built German UI, not the Django Admin. It uses the public section
names in its navigation:

- Willkommen
- Mitteilungen
- Hier & Jetzt
- Impulse (gallery)
- Wann & Wo
- Kontakt und Titelbild
- Impressum und Datenschutz

Each navigation item goes to a form for that content area. The dashboard home is a short
orientation page with links, recent update times and buttons to view the corresponding public
anchor (A07). Navigation labels, form labels and error messages are authored in Swiss Standard
German (A03, A05, NF01). The structure is intentionally not a website builder and offers no
page creation, menu editing or arbitrary slug fields.

### 6.2 Views and forms

| Area | Form/fields | Save behavior |
|---|---|---|
| Kontakt und Titelbild | Company name, street, postal code, city, phone; title heading/text and title image slot | Save updates central settings and/or the title slot; success message, redirect back |
| Willkommen | Heading, rich-text body, portrait image slot and alt text | Save publishes immediately |
| Hier & Jetzt | Heading, rich-text body, salon image slot and alt text | Same |
| Impulse | Heading, optional intro, gallery upload/management link | Text and gallery save independently; gallery has its own page |
| Wann & Wo | Heading, multiline hours text, rich-text directions, address/phone (read-only summary with link to contact editor) | Hours line breaks preserved; address/phone centrally edited |
| Mitteilungen | Title, plain text, start date, end date, active checkbox | Date validation; direct publish |
| Impressum und Datenschutz | Legal title/body for each page | Direct publish |
| Galerie | Upload, preview/status, publish toggle, alt text, order, delete | Dedicated actions with confirmation |

Each view is a normal Django view bound to a model form (or a small form for a group of
singleton fields). The dashboard app calls domain services for image operations and deletion.
Forms use explicit whitelists; no `ModelForm` with `fields="__all__"` is exposed to the
operator. The only fields the operator can edit are the editorial fields listed in 5.3.

The "Willkommen", "Hier & Jetzt" and other forms use shared `SectionContent` rows, but the GET
and POST code validates that the request's section key is one of the fixed values. There is no
universal record picker exposed to the owner. A hidden field containing the key is validated
against the allowed set.

Image slots are edited on the relevant content page or on a compact "replace image" form. Upload
and save are one request: an invalid upload must not change the existing image. The form
processes/validates the new image before replacing the slot; a failure re-renders the form with
the old image still referenced (C05, A05). Only after successful processing and database update
is the old asset cleaned up.

### 6.3 Direct publish and messages

There is no draft/review step (A04). A valid save is visible on the next public request; forms
never require a cache purge. Success messages say, for example, "Gespeichert. Die Änderung ist
auf der Website sichtbar." Error messages are specific and understandable, e.g. "Das Bild
konnte nicht verarbeitet werden. Das bisherige Bild bleibt erhalten." Invalid input re-renders
the form and preserves existing stored data (A05). The dashboard is not cached.

### 6.4 Accessibility and responsive behavior

- Forms use real `<label>` elements, error lists with links to fields, `aria-describedby`, and
  focus management. The first invalid field receives focus after a failed submit.
- Navigation uses landmarks and a skip link; active section is indicated with `aria-current`.
- The layout reflows at 360 px; upload controls, textareas and buttons are usable on small
  screens (A08). Images are displayed as previews with explicit dimensions.
- The drag-and-drop reorder has button alternatives ("nach oben"/"nach unten") that work
  without JavaScript and with keyboard (G05).
- The gallery list shows status badges with text, not colour alone ("Sichtbar", "Ausgeblendet").
- The rich-text toolbar buttons are keyboard focusable with accessible names.

### 6.5 Routing and state

The dashboard is server-rendered with traditional POST/redirect/GET. No JSON endpoints are
needed. Actions that change state (save, hide, publish, reorder, delete) are POST requests with
CSRF tokens. Delete uses a confirmation page and a POST; it is never a GET. The dashboard's
forms include the CSRF token via `{% csrf_token %}`; the small JavaScript does not bypass the
token. After a successful mutation, redirect to the list/form with a flash message. After a
failed validation, render the form with errors and the submitted values.

### 6.6 Django Admin separation

The standard Django Admin at `/admin/` remains available for technical administrators
(`is_staff`, typically superuser). The operator is not staff and is never linked or redirected
to `/admin/`; testing verifies that the operator receives 403/redirect and cannot perform
admin actions. Django Admin registers the content models for technical management. Rich text
uses the same `SanitizedHTMLField`; image creation/replacement in Admin uses the same upload
service/forms, not raw file fields, so the security guarantees do not depend on which UI is
used. Technical admins can create users, reset passwords and assign the editor group.

The technical admin is not the operator's primary interface. It may expose model internals,
which is acceptable for technical staff and excluded from operator navigation. Admin URLs are
still protected by Django's staff checks; hiding links is not a security measure (S03).

---

## 7. Authentication and authorization

### 7.1 Accounts and setup

- Django's built-in `User` model, `django.contrib.auth`, sessions and password hashing.
- No public registration, no self-service password reset, no email infrastructure.
- A technical admin creates the operator account and sets an initial password through Django
  Admin or a management command in a controlled environment; the user changes it on first
  login if that option is enabled. No default users or documented standard passwords are
  created (S06).
- A data migration or idempotent management command creates the `Redaktion` group with
  view/add/change/delete permissions for the editorial models. It does not create users.
- The operator account has `is_staff=False` and `is_superuser=False`, and belongs to
  `Redaktion`. Technical staff use separate staff/superuser accounts.

The app does not implement a second user model or custom JWT/session scheme. Django Auth is
the single authentication mechanism, as required.

### 7.2 Authorization model

Every dashboard view is protected by:

1. `LoginRequiredMixin` / `login_required` (unauthenticated requests are redirected to
   `/anmelden/` with no content leaked), and
2. a permission check (`permission_required` or a custom `EditorRequiredMixin`) for a model
   permission such as `content.change_sitecontent` or a shared `dashboard.access` permission.

The `Redaktion` group is the only group granted those permissions. There is no permission
based solely on a hidden link. Direct URL requests and direct POSTs without permission fail
with 403/redirect. The operator cannot access `/admin/` because `is_staff` is false, and cannot
manage users because no `auth` change permissions are granted to the group. The technical
admin, by definition, has staff/superuser privileges.

Mutations are CSRF-protected and use POST. GET endpoints are read-only. The public image
endpoint has its own publication check, not an auth check; the staff preview endpoint requires
an authenticated editor. Object selection is constrained to the fixed singleton keys or the
gallery model, and reorder requests validate that every submitted item belongs to the gallery
and is editable.

### 7.3 Login throttling

S06 requires failed login attempts to be limited. The implementation uses Django's built-in
cache framework with `DatabaseCache` (shared across worker processes, no new dependency):

- On login POST, derive a key from a keyed hash of the client IP and normalized username. The
  hash uses `SECRET_KEY`; the cache does not store raw IP addresses.
- Count failures for a 15-minute window; after 5 failed attempts, reject further attempts for
  that key for 15 minutes with a generic German message. Do not reveal whether the username
  exists (no user enumeration).
- A successful login clears the counter. The limiter never logs passwords or raw credentials.
- Client IP handling honors proxy headers only when explicitly configured as trusted by the
  deployment; otherwise `REMOTE_ADDR` is used. Misconfigured proxying is documented and tested
  via settings.
- `DatabaseCache` requires the setup command `python manage.py createcachetable`; deployment
  docs include it. Tests use an in-memory cache.

The login view is a small subclass of Django's login view using the same auth function; the
throttle is not applied to logout or public pages. No account lockout is stored on the user
record, so a technical admin can recover access by resetting a password and waiting for the
window, without a permanent denial-of-service state.

### 7.4 Session and logout

Sessions use Django's database session backend, secure and HttpOnly cookies in production,
`SameSite=Lax`, and a configurable age. Logout is a POST form; Django 5's logout view only
accepts POST. After logout, the session is flushed and any dashboard URL redirects to login
again (A06). The login page is not cached and is marked noindex. Failed login responses use
the same generic message and timing shape as far as practical. No session data is placed in
URLs.

### 7.5 Password and account policy

Django's standard password validators remain enabled, with a minimum length of 12 characters
for this low-volume admin account. Passwords are never in source control or fixtures (S01,
S06). Technical admins can reset a password in Django Admin; no password-reset email path is
built. A `SECRET_KEY` from the environment is mandatory in production; development/test use a
separate explicit dummy value and never the production value.

---

## 8. Rich-text editing and server-side sanitization

### 8.1 Requirement and threat model

C02 allows bold, italic, paragraphs, lists and safe links, and explicitly forbids script,
arbitrary HTML and free CSS. The editor is an input convenience, not the security boundary.
The server treats every submitted body as untrusted, including submissions from Django Admin
or crafted HTTP requests. Stored HTML is sanitized before it can be rendered; templates
autoescape everything except the explicitly sanitized field.

### 8.2 Canonical HTML subset

The only stored/displayed rich-text tags are:

`p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a`

Allowed `a` attributes are `href` and `title`; the sanitizer adds
`rel="noopener noreferrer"`. URL schemes are restricted to `http`, `https`, `mailto` and
`tel` (plus relative internal URLs, which are needed for the site's own anchors). `javascript:`,
`data:`, `vbscript:`, inline event handlers, `style`, `class` and unknown attributes are
removed. Comments are stripped. No headings, tables, images, iframes, SVG, forms or embedded
content are accepted inside rich text; those are separate, controlled components.

The editor's output is normalized to this subset by `nh3.clean()` with an allowlist. Unknown
tags are removed (their text content may remain), dangerous elements are removed, and
malformed HTML is repaired by the parser before output. The result is stored in the database.
The template renders it through a small `rich_text` filter whose implementation asserts the
value has been sanitized and marks it safe; no template passes raw user HTML to `|safe`.

`SanitizedHTMLField(TextField)` overrides `pre_save` to run the sanitizer, so every persistence
path (dashboard form, Django Admin, future services) shares the same enforcement. Model forms
call the same cleaner for validation and can report that unsupported formatting was removed
without rejecting the rest of the text. Tests assert the allowlist and the stripping of
`<script>`, event attributes, `javascript:` URLs, `<style>`, `<iframe>` and `<svg>`.

### 8.3 Dashboard editor

The operator gets a small contenteditable-based editor rendered into a normal form field:

- A labelled editable region plus toolbar buttons for bold, italic, bulleted list, numbered
  list and link insertion.
- JavaScript keeps a hidden/associated `<textarea>` in sync on input. The form posts the HTML
  in that field; server sanitization remains authoritative.
- The toolbar uses only built-in browser editing behavior for this narrow feature set. If a
  future browser removes a behavior, the fallback is to edit the raw HTML in a labelled
  textarea; no operator workflow depends on client-side security.
- On paste, plain-text paste is offered as the default to avoid importing arbitrary styles;
  server sanitization still runs regardless.
- If JavaScript is unavailable, the underlying textarea remains usable for technical editing;
  an explanatory message is shown. This is a degraded path, not a requirement for the operator.
- The editor has `role="textbox"`, `aria-multiline`, an accessible name, keyboard focus styles
  and visible labels for every toolbar button. The stored HTML is rendered with the same
  `.rich-text` CSS in preview/public pages.

This custom editor is intentionally small. It does not attempt Word-processor fidelity. The
alternative (Quill or similar) was rejected because it adds a large external JavaScript asset,
its own HTML dialect and updates for a narrow formatting requirement. See section 19 for the
decision point if the Product Owner wants richer editing.

### 8.4 Other text fields

Multiline plain-text fields (opening hours, announcements) are escaped and rendered with line
breaks preserved; they are not run through the rich-text sanitizer and cannot inject markup.
Headings and titles are plain `CharField` values, autoescaped. Links produced by the site's own
helpers are built from allowlisted route names or configured external URL templates, not from
editor-supplied raw attributes. Dashboard form fields accept only the allowed fields for their
section; unknown POST keys are ignored.

---

## 9. Image uploads, optimization, storage and access control

### 9.1 Accepted files and limits (proposed defaults)

| Parameter | Proposed default | Rationale |
|---|---|---|
| Accepted formats | JPEG, PNG, WebP | Common raster photo formats named in requirements; SVG/HTML/executable/GIF are not accepted |
| Max upload size | 15 MiB per file | Covers phone/camera photos while bounding resource use |
| Max dimensions | 8,000 × 8,000 px and 40 megapixels | Reject decompression bombs and pathological images |
| Multiple upload batch | At most 20 files per request | Bounds synchronous processing; the owner can repeat |
| Output format | WebP, quality 82 for variants, quality 85 for master | Browser support; efficient delivery; strip metadata |
| Master max long edge | 2,560 px | Enough headroom for site images; reduces storage |
| Variants | `thumb` 480, `medium` 1024, `large` 1920 (long edge, no upscaling) | Gallery grid, tablet/lightbox, large view |
| Max pixels checked | 40,000,000 | Lower than Pillow's default safety limit; explicit check before decode |

All limits are settings (environment/config) so the Product Owner can adjust them without
code changes if needed; the initial values are documented in the README and `.env.example` as
non-secret configuration. The defaults are proposals for architecture review, not hidden
requirements. HEIC is intentionally unsupported (decoder/library cost and licensing); the UI
explains accepted formats. The owner must export HEIC photos as JPEG if necessary.

### 9.2 Upload pipeline

1. The form checks the file size and the submitted content type/extension as a fast reject;
   neither is trusted for acceptance.
2. Pillow opens the file; format is checked against the explicit allowlist. An invalid image
   or unsupported format is rejected with a German message.
3. Dimensions and pixel count are checked; Pillow's decompression-bomb warnings are turned
   into rejections. Animated/multi-frame files and SVG are not accepted.
4. The image is loaded, EXIF auto-orientation is applied, and pixel data is read. EXIF/XMP/
   IPTC/GPS/comments are not copied to output. Only a minimal color profile may be retained if
   present and safe; all other metadata is dropped.
5. A new image is created and saved in the output format with a generated filename. No bytes
   from the upload are served.
6. A sanitized master (bounded to 2,560 px) and three WebP variants are generated, with known
   dimensions and byte sizes. The original upload is discarded after processing.
7. Files are written under a private root using temporary names, then the `MediaAsset` and
   `ImageVariant` records are created atomically. If any step fails, temporary files are
   removed and no asset is attached; an existing image in a site slot remains untouched.
8. On success, the asset is attached to the gallery item or site slot. Gallery uploads default
   to `is_published=False`; site image saves are explicit replacements and become public.

The service returns typed validation errors for the UI rather than raising raw exceptions to
the browser. Errors are logged without file contents or secrets (S09). Tests use Pillow to
generate synthetic JPEG/PNG/WebP files; no real photos or customer data are needed.

### 9.3 Private storage and delivery

`PRIVATE_MEDIA_ROOT` is a configured filesystem directory outside the repository and outside
`STATIC_ROOT`. A custom private storage class refuses to produce URLs. A gallery or site image
is never exposed by a static `/media/...` mapping.

Public delivery endpoint:

- `GET/HEAD /medien/<public_id>/<variant>/`
- Look up `MediaAsset` by unguessable public UUID, then `ImageVariant` by allowed `variant`.
- Apply `is_public(asset)` (published gallery item or referenced site image).
- Return 404 for hidden, deleted, unknown or missing-file cases; do not reveal whether an asset
  exists but is hidden.
- On success, return the file with the verified `image/webp` content type, `X-Content-Type-
  Options: nosniff`, a generated filename (not the upload name), and an ETag/Last-Modified for
  conditional requests. No directory listing or user-controlled path is possible.
- `Cache-Control: no-cache` (revalidation) is the default. This means an image that is hidden
  or deleted stops being served on the next revalidation rather than remaining behind a long
  browser/proxy cache. The architecture does not rely on a CDN purge capability. ETags keep
  revalidation cheap. Any future caching layer must preserve this policy or provide an
  equivalent invalidation mechanism; this is a documented constraint for S08/G06.
- Staff preview uses `/dashboard/medien/<public_id>/<variant>/`, requires the editor
  permission, and sends private/no-store caching headers. It does not satisfy anonymous public
  access and does not bypass the public policy for anonymous requests.

```mermaid
sequenceDiagram
  participant B as Anonymous browser
  participant D as Django media view
  participant DB as SQLite
  participant FS as Private media root

  B->>D: GET /medien/<public_id>/<variant>/
  D->>DB: Find MediaAsset, variant and publication policy
  alt Unknown, unpublished or deleted
    D-->>B: 404 (no body details)
  else Public and file present
    D->>FS: Read generated variant
    D-->>B: 200 image/webp, ETag, Cache-Control: no-cache
  end
```

The "unpublished gallery image not retrievable through its former URL" requirement (G06, S08)
is met at the application delivery boundary. Copies already downloaded or cached by a third
party cannot be recalled; that limitation is acknowledged in the requirements. The delivery
layer's no-cache policy deliberately prioritizes effective withdrawal over long-lived image
caching; ETag revalidation keeps subsequent loads efficient.

### 9.4 Why not public media or signed URLs?

A public static media root is the simplest Django setup but violates G06/S08: an unpublished
or deleted file remains at its URL until files are deleted, and deletion cannot revoke copies or
cached responses. Signed URLs with expiry add URL rotation, clock handling and signing code
without solving browser cache after a hide; they also complicate stable image URLs in pages.
The application-checked view is small and auditable: one policy function, one file-serving
view. For the expected traffic (a local salon site with a gallery of roughly 50 images), the
small per-request Python work is acceptable; if load later justifies it, an `X-Accel-Redirect`
handoff can be added behind a setting while keeping the same authorization check.

### 9.5 Deletion and replacement

- `media.services.delete_unreferenced_asset(asset)` checks all gallery/site references and, if
  none remain, deletes the asset row and variant rows; file deletion is scheduled with
  `transaction.on_commit` so a rolled-back transaction never removes files needed by the old
  state.
- Gallery deletion deletes the `GalleryItem` via the service and then removes the asset if
  unreferenced. It removes the master and all variants; no orphan variant is left in the
  production media store.
- Site image replacement points the slot to the newly processed asset, then deletes the old
  asset if it is no longer referenced. An upload/processing failure does not change the slot or
  delete the old files.
- `MediaAsset` references use `PROTECT`; accidental loss of a shared asset is prevented and
  surfaces as an error rather than a broken page. Orphan cleanup after a process crash is a
  maintenance concern, not an automated feature; a documented one-off management command may
  be added in a later maintenance PR only if required.
- Public requests for deleted assets return 404. Dashboard previews for deleted assets also
  return 404.

### 9.6 Image accessibility

Every gallery item and site image has an alt text field and a decorative flag. If a non-
decorative image has no alt text, the form shows a German validation error; decorative images
render `alt=""`. The editor can use the decorative checkbox for purely ornamental images. The
public image delivery view is not itself an accessible content interface; the surrounding
template supplies alt text and dimensions. The logo/name link has an accessible name.

---

## 10. Gallery management

### 10.1 Upload and publication default

The gallery page has a file input with `multiple` and a clear label. It supports up to the
configured batch limit. Each file is processed by the same image service; the batch is
all-or-nothing by default: if any file is invalid, the form reports the affected file(s) and no
new items are created. This keeps a partial failure from silently changing the gallery. (If
large batch processing becomes a problem, a later change can switch to per-file results; that
is a scope decision, not a hidden behavior.)

A checkbox "Neu hochgeladene Bilder veröffentlichen" is **unchecked by default**. The list
shows a badge "Ausgeblendet" until the editor explicitly publishes. This satisfies G11 ("only
explicitly approved images are publicly reachable"). For technical users, the database default
is also false, so there is no accidental publication if a request omits the field. Publishing
is a separate POST action; hiding is the inverse. The owner can also select multiple items for
a batch visibility action if implemented; the core acceptance path is per-item.

### 10.2 Overview

The gallery list shows, for each item:

- thumbnail preview from a staff-authorized view,
- status text/badge (visible/hidden),
- alt text or "decorative" indicator,
- ordering controls and edit/delete links.

The list is ordered by `sort_order, id`, which is the public order factor. Hidden items remain
visible to the editor (G06) and are clearly marked. Empty galleries show a German explanation
and upload control, not an empty public section.

### 10.3 Reordering

`sort_order` is persisted on every item. Reordering accepts the complete ordered list of
gallery item IDs for the gallery; the server verifies that the ID set matches exactly the
current items and the user has permission, then updates orders inside a transaction. Hidden
items participate in ordering, so restoring an item does not move it to the end unexpectedly.
The stored order survives reload and drives the public query (G04).

The UI provides drag-and-drop as an enhancement (HTML5 drag events on list items) and visible
"Move up"/"Move down" buttons that submit a normal POST form (G05, keyboard and no-JS
alternative). Drag-and-drop updates the DOM and submits the same order form; no separate API
is needed. A reorder request with missing/extra/foreign IDs is rejected with no partial update.
The list is not sorted by a client-only array of visible items.

### 10.4 Public gallery and lightbox

The public gallery section renders only published items, in stored order:

- A responsive grid of thumbnail links. Each link targets the `large` variant; the grid image
  uses `srcset`/`sizes`, lazy loading and intrinsic dimensions.
- The first image may be loaded eagerly if design/performance testing shows it is above the
  fold; all others stay lazy. This keeps a 50-image gallery usable on mobile (G10, NF03).
- Native `<dialog>` is used for the enlarged view, with a close button, previous/next buttons,
  Escape handling, focus return to the originating thumbnail, and keyboard-operable controls
  (NF04). The large variant is set only when opened. If JavaScript is unavailable, the link
  opens the large image as a normal image page; the enlarged view remains available.
- The dialog itself is not loaded with the large images; no layout shift is caused in the grid.
  Images have explicit `width`/`height`/aspect boxes to reserve space.
- A hidden/deleted item is excluded from the public query and its old public URL returns 404.
  Dashboard previews continue to use the authenticated staff route.

No carousel autoplay, no external lightbox library, no image CDN. JavaScript is a small local
file shared with the dashboard's small scripts. If the gallery has no published items, the
gallery section is omitted or renders its editable heading/intro without an empty image grid.

### 10.5 Deletion

Delete is a two-step action: the list/edit view shows a German confirmation with the image
preview and warning that it is removed from management, public display and storage. Confirming
POSTs to the delete view, which checks permission, deletes the `GalleryItem` and then the asset
and all variants if unreferenced. The list shows a success message. Cancel is a link back. A
direct POST without confirmation is still a valid authorized request guarded by CSRF/permission;
the confirmation is a UX control, not the security boundary.

---

## 11. Time-based announcements

### 11.1 Semantics

- Dates are interpreted in `Europe/Zurich` for all visitors, as specified in section 7.
- `start_date` and `end_date` are inclusive. An announcement is public when
  `is_active` is true and `start_date <= today <= end_date`.
- `today` is obtained from `django.utils.timezone.localdate()`, which uses the configured time
  zone. No visitor time zone or browser clock influences visibility.
- Both dates are required and `end_date` must not be before `start_date`. The model has a
  `CheckConstraint` and a form/model validation message in German.
- An inactive announcement is never shown, regardless of date (M04).
- New announcements default to active (`is_active=True`); the dashboard shows the checkbox
  clearly. This makes "save = publish" consistent for an announcement whose dates are already
  set, while still allowing a manual off switch. The Product Owner should confirm this default
  (see section 19).
- Multiple valid announcements are ordered by `start_date`, then `id`. No manual ordering or
  cover image is required.

### 11.2 No background job

The query is evaluated when the public page is rendered. No cron job, Celery worker, signal
or scheduled task is needed, satisfying M05 and avoiding an operational dependency. There is
no page-level cache with a TTL that could keep an expired announcement visible; if a future
deployment adds caching, the query must remain time-derived or the cache must be invalidated.
The architecture explicitly rejects a background job only for the purpose of toggling
announcements. The database stores dates, not precomputed visibility flags.

### 11.3 Dashboard

The "Mitteilungen" page lists announcements with title, effective period, active state and
automatic status (e.g. "Aktiv, gültig ab ...", "Inaktiv", "Abgelaufen") to help orientation.
The form has title, plain-text body, start date, end date, active checkbox. Date inputs use
Swiss-friendly parsing/display; the stored values are ISO dates. Error messages identify the
specific invalid field. A saved active announcement with a future start is invisible until the
start date and becomes visible without any further save or deployment (M03, M05).

The public section renders title and text, preserving line breaks, and only exists when the
queryset is non-empty (F09). No empty container is emitted. Announcement text is escaped plain
text, not rich HTML; this keeps notices safe and simple. If rich formatting is desired later,
it can reuse `SanitizedHTMLField` after a separate scope decision.

---

## 12. Security and privacy

### 12.1 Controls mapped to requirements

| Requirement | Control |
|---|---|
| S01 | `.env.example` with placeholders only; settings read secrets from environment; `.gitignore` excludes `.env`; no keys in templates or docs; tests/CI use dummy values |
| S02 | `.gitignore` excludes virtualenvs, databases, private media, backups, local logs; no customer photos or production dumps in repository; synthetic test images only |
| S03 | Every dashboard view and mutation uses Django Auth + explicit permission checks; public image endpoint checks publication; Django Admin uses `is_staff`; hidden links are not relied on |
| S04 | Production settings require `DEBUG=False`, explicit `ALLOWED_HOSTS`, `SECRET_KEY`, HTTPS, secure session/CSRF cookies, proxy header configuration only when trusted; deployment checklist |
| S05 | CSRF middleware, autoescaping, `nh3` allowlist sanitizer on rich text, server-side form/model validation, ORM-only queries, no raw SQL from user input |
| S06 | No default users/passwords; password validators; DB-cache-backed login throttling by IP/username hash; no public registration; technical admin resets passwords |
| S07 | Upload size/type/decodability checks; Pillow pixel limit; re-encode to WebP; strip metadata; no SVG/executable/HTML; random filenames; private root not served |
| S08 | Publication policy at delivery; public image URLs 404 when hidden/deleted; `Cache-Control: no-cache`; no public media mapping; test coverage |
| S09 | `DEBUG=False` in production; generic error pages and login errors; logs omit passwords, file bytes, secrets and sensitive body content; 404 for hidden/missing media |
| S10 | Pinned requirements/lockfiles; CI dependency audit; supported versions; reproducible install commands documented |
| S11 | CI and pre-release `python manage.py check --deploy`; warnings resolved or documented as accepted risk with owner approval |
| S12 | Automated tests for unauthorized changes, role separation, malicious rich text, invalid uploads and direct hidden-image URLs; see section 15 |

### 12.2 Additional hardening

- **Headers:** production config sets `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS='DENY'`,
  a restrictive `Referrer-Policy`, secure cookies, and HSTS only after HTTPS is verified for the
  actual host. A CSP is not required for this scope because there are no third-party scripts or
  inline scripts; if added later, it must allow the local admin/editor scripts and be tested.
- **Sessions:** database-backed sessions, `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE`
  in production, `SameSite=Lax`, session expiry configured. Logout POSTs.
- **CSRF:** all state-changing routes require CSRF. The public one-pager has no forms; the
  login and dashboard forms use the standard token.
- **Open redirects:** the login redirect only accepts `next` validated by Django's
  `url_has_allowed_host_and_scheme`; externally supplied URLs are rejected. External links in
  rich text are sanitized to allowed schemes; outbound directions links are built from server
  data.
- **File handling:** no upload path comes from the filename; no `MEDIA_URL` serving; no
  `collectstatic` inclusion of private media; file permissions configured by the deployment.
- **Logging:** standard Django logging at appropriate levels; no request-body logging of
  login forms or uploaded files; production error emails (if configured) must not include
  secrets. Log retention and hosting logs are disclosed in the privacy statement by the
  Product Owner/host.
- **Data minimization:** no analytics/trackers, no external fonts, no embedded maps, no
  newsletter, no visitor accounts. Public pages do not set a session cookie. Login sets only
  the necessary session and CSRF cookies. Django admin logs administrative actions; these are
  not public.
- **Privacy statement:** the text must be finalized against the actual hosting/logging setup
  (section 11 of requirements). The code must not claim less processing than exists; deployment
  docs list what the application and typical host may log. External directions navigation is
  disclosed.
- **Admin surface:** `/admin/` is not linked publicly; staff-only; technical admins must use
  strong unique credentials. No default admin path changes are proposed as security; the path
  can remain standard.
- **Secret handling:** `SECRET_KEY`, database path, media path, allowed hosts and proxy trust
  are environment settings. No secret is written to logs or templates. `.env.example` contains
  placeholder values only.

### 12.3 Non-goal

The architecture does not replace a security review of the deployed configuration or legal
review of the privacy statement. S12 note requires tests, not a guarantee of absolute security.
The Product Owner must review production settings, dependencies and hosting logs before launch.

---

## 13. Tailwind CSS and frontend build

### 13.1 Build design

- Tailwind CSS 4 is the only CSS framework. Source is `assets/css/input.css`, using Tailwind's
  CSS-first import and a small set of design tokens for brand colours, spacing, typography and
  focus rings.
- Content scanning covers `templates/`, `dashboard/templates/` and the small JS files. Dynamic
  class names are avoided; classes toggled by JS are present in source or explicitly safelisted.
- The official `@tailwindcss/cli` is run through `npm run build:css` (minified output for
  static assets). `package.json` and `package-lock.json` pin exact versions; Node 22 LTS is
  used in development and CI.
- Generated `static/css/app.css` is committed. Production has no Node dependency and no runtime
  CSS generation. CI runs the build and fails if the committed file differs, so the CSS cannot
  drift from templates without review. This is a deliberate trade-off: a larger diff on style
  changes in exchange for reproducible, provider-independent deployment.
- No PostCSS pipeline, SASS, CSS-in-JS or component library is added. Tailwind's utility
  classes and a few hand-written component classes in `input.css` suffice. Rich-text output
  styling is defined with explicit `.rich-text` selectors for the allowed tags, not an extra
  typography plugin.
- No external fonts or icon packages. A system font stack and inline SVG/accessibility-friendly
  text labels are used (NF05). Brand fonts, if approved later, must be self-hosted with a
  license and would require a scope/licensing decision.

### 13.2 Tailwind configuration and brand

`input.css` defines `@theme` tokens such as `--color-brand-*`, focus colours and spacing
scales. Actual hex values await the approved design/logo assets. Until then, neutral tokens
keep templates functional. Design review is a prerequisite for the final public visual
implementation (requirements section 15/open decisions); this architecture does not invent a
brand palette.

Tailwind is used for:
- responsive header/mobile navigation,
- one-pager section layout and typography,
- dashboard forms/lists and status badges,
- gallery grid and dialog overlay,
- focus-visible and reduced-motion styles (no gratuitous animation; `prefers-reduced-motion`
  respected).

### 13.3 JavaScript

Small plain JS files are served from `static/js/` with `defer`:

- `editor.js`: rich-text toolbar and hidden textarea synchronization.
- `gallery.js`: `<dialog>` lightbox behavior, lazy setting of the large image, keyboard/focus
  handling, previous/next.
- `dashboard.js`: drag-and-drop ordering enhancement; progressive enhancement of forms.

No build step is required for JS (ES2020-class syntax, supported evergreen browsers). No
client-side validation is a security boundary; server validation always applies. JS is
cache-busted by the staticfiles storage hash in production; during development Django's
staticfiles server serves files. No inline script is required; if inline data is needed it is
passed via `data-*` attributes or `json_script` and never interpolated into executable source.

### 13.4 Responsive and accessibility checks

Design and implementation are checked at 360, 768 and 1440 CSS pixels (NF02), with no
horizontal scrolling. Keyboard-only navigation, visible focus, skip link, semantic landmarks,
heading order, form labels/errors, contrast and alt text are checked manually (NF04). The
mobile menu must not cover the phone/address or obscure content (F02, F11). These checks are
part of the PR acceptance and final manual acceptance, not an automated CSS screenshot suite.

---

## 14. Dependency management

### 14.1 Files and versioning

- `requirements.txt`: exact runtime versions, produced from a small `requirements.in` with
  pip-compatible pins. Direct dependencies: Django, Pillow, nh3. No transitive package is
  allowed to remain unpinned.
- `requirements-dev.txt`: development/CI-only tools (for example `coverage` if the team uses
  it; `pip-audit` for dependency vulnerability checks). Test runner itself is Django's built-in
  test runner.
- `package.json` / `package-lock.json`: build-time Tailwind CLI and its exact dependency tree.
  Node is not needed at production runtime.
- `README.md` documents the creation of a virtual environment, installation from pinned
  requirements, environment variables, migration, cache table creation, test command and CSS
  build. Installation is offline-capable when the approved wheelhouse/npm cache is provided.
- Python proposal: 3.13.x; Django 5.2 LTS. Patch updates are applied after tests; major
  upgrades require a separate maintenance PR and Product Owner approval. No floating `latest`.

### 14.2 Supported tooling matrix

| Tool | Role | Production runtime | Dev/CI |
|---|---|---|---|
| Python 3.13 | Interpreter | required | required |
| Django 5.2 LTS | Framework | required | required |
| Pillow | Image processing | required | required |
| nh3 | HTML sanitization | required | required |
| SQLite | Database | required (bundled) | required |
| Node 22 LTS | Tailwind build | not required | required |
| Tailwind CLI 4.x | CSS build | not required | required |
| Git | Source control | deployment artifact only | required |
| GitHub Actions | CI | not needed on server | required for PR checks |

### 14.3 Update and vulnerability policy

- CI runs `pip-audit -r requirements.txt` (or equivalent) and reports known vulnerabilities.
  A failing audit blocks merge unless the Product Owner records an accepted risk with a
  rationale and follow-up date. Network access for CI is a development tool; the application
  itself makes no outbound calls.
- Django security releases and Pillow/nh3 security updates are applied promptly to the LTS
  line. Tailwind/Node are build-only and still pinned and audited at the npm level.
- No dependency is added for a feature that the standard library or Django provides. The
  current proposed runtime dependency set is intentionally three packages. This is below the
  level of a framework/CMS stack and keeps the public repository easy to audit.
- AGPL-3.0 compatibility is considered for every new dependency; licenses are recorded in
  `THIRD_PARTY`/README if the Product Owner requires it. The repository's own code remains
  AGPL-3.0.

### 14.4 Sandbox compatibility finding

The current planning sandbox provides Python 3.13.5 and Git, but **no `pip`, no Node/npm and no
Tailwind CLI**. Django, Pillow, nh3 and Node are not installed. Installation was not attempted
because the assignment forbids installing dependencies and no approved offline wheelhouse or npm
cache was visible. The implementation phase therefore needs one of:

1. a worker/developer image with Python 3.13 + pip/venv and Node 22 + npm, plus an approved
   offline wheelhouse/npm cache, or
2. a Product Owner-approved provisioned toolchain/container image.

Until then, WP-01 (baseline/Tailwind build) and any automated test run are blocked in this
sandbox. Python packages must be aarch64-compatible (`nh3` and Pillow ship prebuilt wheels on
many platforms; the exact cp313/aarch64 wheel availability must be verified in the provisioned
environment). The architecture does not bypass this by downloading binaries from arbitrary
locations or committing a vendored Tailwind binary.

---

## 15. Testing strategy

### 15.1 Principles

- Tests use synthetic data and Pillow-generated images only; no production photos, customer
  data, credentials or real addresses are required.
- The primary suite is the Django test runner (`python manage.py test`) with `TestCase` and
  Django's test client. Tests are fast, independent, repeatable, self-validating and written
  with the change (NF07).
- The database and media roots are temporary in tests. `override_settings` points
  `PRIVATE_MEDIA_ROOT` at a temporary directory; media tests clean it up.
- Security behavior is tested at HTTP boundaries, not only on model methods. A hidden image
  must be tested via its actual public URL.

### 15.2 Test layers and matrix

| Layer | What is tested | Examples |
|---|---|---|
| Model/unit | Constraints, validation, service rules | Announcement `end_date >= start_date`, singleton keys, phone normalization, `is_public` policy, sort-order validation |
| Sanitizer | Allowlist and XSS cases | `<script>`, `onerror=`, `javascript:` href, `<iframe>`, `<svg>`, `<style>`, allowed `strong/em/ul/ol/li/a` |
| Image pipeline | Validation, decode, re-encode, metadata, variants, limits | JPEG/PNG/WebP accepted; SVG/HTML/oversize/decompression bomb rejected; EXIF/GPS absent; variant sizes; no upload filename path |
| Media delivery | Publication and direct URLs | Public gallery image 200; hidden 404; deleted 404; staff preview 200 for hidden; no-cache header; invalid variant 404 |
| Dashboard/auth | Permissions and CSRF | Anonymous redirect/403; editor allowed; non-editor denied; operator cannot `/admin/`; failed login throttle; POST logout invalidates session |
| Forms | Validation and safe failure | Invalid image keeps old site image; invalid text keeps stored text; reorder rejects foreign IDs; delete confirmation workflow |
| Public site | Rendering and requirements | Sections in order; phone/address consistency after edit; hours line breaks; announcements show/hide by date and active flag; gallery order; no empty announcement container; redirects; sitemap/robots |
| JavaScript/manual | Real browser behaviors | Editor sync/toolbar, lightbox keyboard/focus, drag-and-drop plus button fallback, mobile widths, no horizontal scroll |

### 15.3 Required security regression tests

These tests are required in the implementing PRs and are not optional:

1. Anonymous POST/PATCH-like requests to every dashboard mutation endpoint do not change data.
2. A logged-in user without the editor permission gets 403 and no change.
3. The operator account (`is_staff=False`) cannot load `/admin/` and cannot manage users.
4. CSRF enforcement is tested with `enforce_csrf_checks=True` for dashboard mutations.
5. Malicious rich HTML is stripped and never appears as executable markup in the rendered
   public page.
6. Invalid upload formats/sizes/decompression-bomb images are rejected and existing images
   remain intact.
7. Unpublished gallery images return 404 at their public URL; staff preview remains available;
   deletion removes variants and the master file.
8. Hidden media is removed from public gallery HTML as well as the delivery endpoint.
9. `check --deploy` runs in CI with a production-like test configuration; warnings are
   reviewed. `DEBUG=False` and secure cookie settings are asserted.
10. Login throttling rejects repeated failures and generic messages do not disclose whether a
    username exists.

### 15.4 Automation and manual checks

- CI runs the full test suite, Django system checks, Tailwind build/freshness check, dependency
  audit, and the deploy checklist. CI is required for every PR (10.3).
- A manual browser/device checklist covers responsive widths 360/768/1440, keyboard-only
  use, focus visibility, contrast, lightbox open/close, and mobile upload/editing. Formal
  accessibility audit is not part of the MVP; this is an internal QA checklist.
- A 50-image synthetic gallery is used to inspect lazy loading, layout stability and mobile
  usability (G10). Performance is reviewed qualitatively (no external fonts, minified CSS,
  lazy images, no CLS from lightbox). No hard lighthouse threshold is set until hosting is
  chosen; a post-hosting target can be agreed.
- Manual backup/restore drill is performed in a separate test environment and documented
  (section 18/NF12). It is not automated.
- Tests that cannot run in a given environment are reported honestly; no test is skipped to
  make a merge appear green. The current sandbox's missing pip/Node means WP-01's tests/build
  are not runnable until the toolchain is provided.

---

## 16. Development environment and sandbox compatibility

### 16.1 Required developer environment

- Python 3.13 virtual environment with `pip` (or equivalent approved installer) and the
  approved offline wheelhouse containing Django 5.2.x, Pillow, nh3 and their pinned
  transitive dependencies.
- Node 22 LTS and npm with the approved project lockfile/offline npm cache for Tailwind CSS
  CLI, or a provisioned image containing the same versions.
- SQLite CLI (`sqlite3`) for manual backup/restore verification, or a documented Python
  `sqlite3` equivalent.
- Git; no database server or Redis required.
- Environment variables supplied through the shell/deployment; `.env` is local and ignored.
  Settings read `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`,
  `DJANGO_DATABASE_PATH`, `DJANGO_PRIVATE_MEDIA_ROOT`, and production-only security/proxy
  settings. `.env.example` contains placeholders only (S01).
- Commands (documented in README, to be added in WP-01):

```text
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # edit placeholders locally; never commit
python manage.py migrate
python manage.py createcachetable
python manage.py runserver
npm ci
npm run build:css
python manage.py test
```

### 16.2 Current sandbox check

| Capability | Current result | Consequence |
|---|---|---|
| Python | 3.13.5 available | compatible |
| Git | 2.47.3 available | compatible |
| SQLite | 3.46.1 available in Python | compatible |
| pip/venv | not available (`python -m pip` missing) | cannot install/test dependencies |
| Django/Pillow/nh3 | not installed | tests blocked |
| Node/npm | not available | Tailwind build blocked |
| Tailwind CLI | not available | CSS generation blocked |
| Network/approved wheelhouse | not verified/visible | no dependency installation performed |

The assignment explicitly prohibits installing dependencies and bypassing sandbox restrictions.
No installation or network workaround was attempted. This is a reported missing dependency, not
an architectural choice. WP-01 and all test/build execution require the Product Owner or
platform to provide the toolchain described above. The architecture's runtime requirements are
otherwise conventional and are expected to be portable to any standard Linux/Python hosting
environment.

### 16.3 Test and production separation

Development uses a local SQLite file and private media root excluded by Git. Test data consists
of generated images and synthetic text; no real customer photos. Production credentials,
databases, logs, uploaded photos and backups never enter the repository (S02). A production-like
settings module is used only with explicit environment values; `check --deploy` is run there
before release (S11).

---

## 17. Deployment considerations without a hosting provider

No provider, domain, DNS or production deployment is selected here. The following requirements
are provider-independent and must be satisfied by whichever host is chosen later.

### 17.1 Process and persistent storage

- Run a WSGI Python process (Gunicorn or host equivalent) with the Django application; no
  background worker or scheduler is required.
- SQLite database file on a persistent, backed-up filesystem location. Do not use an ephemeral
  container filesystem for production data. The file must be writable by the app user and
  excluded from Git.
- `PRIVATE_MEDIA_ROOT` on a persistent filesystem, writable by the app user, with permissions
  that prevent other users on the host from reading it. It must not be mapped to any public web
  path. The database and private media paths should be on the same host/volume if possible so
  manual backup and restore can be consistent.
- `STATIC_ROOT` is generated by `collectstatic`; static files may be served by the reverse
  proxy. They contain no user images or secrets.

### 17.2 Environment and TLS

Production settings must receive at least: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`,
`CSRF_TRUSTED_ORIGINS` if needed, database path, private media root, and secure cookie
settings. If TLS terminates at a reverse proxy, enable `SECURE_PROXY_SSL_HEADER` only with the
known trusted proxy and set `SESSION_COOKIE_SECURE`/`CSRF_COOKIE_SECURE`. HSTS is enabled only
after HTTPS is confirmed for the domain; include subdomains only if appropriate. The app must
return no debug tracebacks. `python manage.py check --deploy` is run and any remaining warning
is documented as accepted risk by the Product Owner.

### 17.3 Release procedure (manual)

1. Back up the production database (and record media path state) before migrations/major
   releases, using the documented manual procedure.
2. Deploy pinned code and built static CSS (CSS is committed; `collectstatic` copies it).
3. Install pinned requirements in the environment (the production host may receive a prepared
   virtualenv/artifact).
4. Run `python manage.py migrate`.
5. Run `python manage.py createcachetable` once (or verify it exists).
6. Run `python manage.py collectstatic --noinput`.
7. Restart the WSGI process; verify `/`, legal pages, image delivery, login and dashboard.
8. No automatic deploy is configured; the Product Owner approves the release.

### 17.4 Scaling and hosting triggers

The architecture targets one small process group. If the host uses multiple app workers,
`DatabaseCache` (not locmem) remains correct for login throttling; SQLite handles the low write
volume but concurrent writes should be monitored. A move to PostgreSQL or multiple servers is
not part of the first version; it would require a separate architecture review, not a silent
change. Image delivery through Django is acceptable at the expected scale; an X-Accel-Redirect
optimization can be added later only if load testing justifies it.

### 17.5 What is intentionally not decided

Hosting provider, server OS, reverse proxy product, domain/DNS migration, TLS certificate
service, log retention, off-site backup destination, deployment automation and monitoring are
all deferred. The architecture avoids features that depend on any one of them. The manual
backup and restore process must be tested in a separate environment before production; it is
documented in section 18 and the release docs.

---

## 18. Manual database backup and restoration

### 18.1 Scope and limitation

Backup is deliberately manual (requirements section 12). No backup dashboard, scheduler, cron
job, cloud service or automatic upload is implemented. The Product Owner performs a consistent
database backup roughly annually or after significant operator changes. The application
supports this with documentation and a simple file-based SQLite setup. A database backup does
not include images; original photos remain with the operator. Media loss may require
re-uploading or restoring `PRIVATE_MEDIA_ROOT` if a separate copy was made.

### 18.2 Backup procedure (SQLite, Linux reference)

Use SQLite's online backup API or CLI rather than copying an in-use database file:

```sh
# On the production host, as the application/deployment user.
mkdir -p /var/backups/coiffeurimpuls
sqlite3 /srv/coiffeurimpuls/var/db.sqlite3 \
  ".backup '/var/backups/coiffeurimpuls/coiffeurimpuls-$(date +%Y%m%d-%H%M).sqlite3'"
sqlite3 /var/backups/coiffeurimpuls/coiffeurimpuls-YYYYMMDD-HHMM.sqlite3 \
  "PRAGMA integrity_check;"
```

If the `sqlite3` CLI is unavailable, use a short Python command with
`sqlite3.Connection.backup()`; the README documents the equivalent and the backup file is still
a normal SQLite database. The backup file should be copied to a location the Product Owner
controls, with appropriate access restrictions. No secret or media content is embedded in the
SQLite file except text entered by the operator and metadata; protect it accordingly.

Media files are **not** part of this database backup. The architecture documents the media
paths separately:
`<DJANGO_PRIVATE_MEDIA_ROOT>/masters/` and `<DJANGO_PRIVATE_MEDIA_ROOT>/variants/`.
If a complete restoration of the website including currently uploaded images is wanted, the
owner/host must also retain a copy of that private directory. The requirements state that
original photos live locally with the operator and that automated photo backup is not
required; a re-upload from originals is the documented fallback.

### 18.3 Restore procedure and verification

1. Use a **separate test environment** and a copy of the backup; never overwrite the live
   database during a test.
2. Stop the app process (or use a separate directory) so no writes occur.
3. Place the backup SQLite file at the configured database path, preserving permissions.
4. Ensure the schema matches the deployed code. If restoring an older backup across a release,
   run the normal `migrate` on the restored copy only after review; do not run migrations
   blindly against a production backup without a copy.
5. Run `sqlite3 <db> "PRAGMA integrity_check;"` and start the app, or run Django system checks.
6. Verify `/`, legal pages, dashboard login (with a test account) and media delivery. Check
   that referenced media files exist; missing media returns 404 and can be re-uploaded.
7. For production, follow the same sequence with the app stopped and the Product Owner's
   approval. Record the backup file used, date, operator and any media copy location.

The application does not implement restore UI or a backup command. This is a documented manual
process, tested once in a separate environment before live use (NF12). If the database and
locally held originals are the only available assets, image rows may point to missing files;
the fallback is re-upload via the dashboard, which regenerates variants and repairs links. The
backup documentation must state this clearly.

### 18.4 Retention and validation

The Product Owner chooses retention and off-site location. Recommended: keep at least the last
two manual backups until a successful restore test; keep a copy outside the hosting account.
A restore drill should be repeated after significant schema changes. These are operational
recommendations, not automated features.

---

## 19. Architectural trade-offs, risks and open decisions

### 19.1 Major trade-offs

| Decision | Benefit | Cost / alternative |
|---|---|---|
| SQLite | Simple, cheap, easy manual backup, no DB service | Limited write concurrency; single-host deployment; migration to Postgres later if scale changes |
| Server-rendered Django Templates + small JS | Few dependencies, accessible progressive enhancement, simple security model | Fewer interactive UI patterns; editor/lightbox require small hand-written JS; no offline/SPA capabilities |
| Custom contenteditable editor + nh3 | No large editor dependency/licence; strict allowlist; smallest attack surface | Less polished than a mature editor; limited formatting by design; browser editing behavior needs manual tests |
| Application-mediated private media delivery | Directly satisfies G06/S08; simple revocation; no public media mapping | Every image request hits Django; no long-lived CDN caching; no `no-cache` trade-off resolution except cache revalidation; future proxy handoff may help |
| Tailwind CSS committed output | Production needs no Node; provider independence; reviewable CSS | Committed generated CSS diffs; CI must check freshness; Node required for style work |
| Synchronous image processing | No queue/worker, no additional infrastructure | Large/slow batches can delay a request; batch limits and all-or-nothing validation mitigate |
| Database cache for login throttling | No Redis/extra package; shared across workers | Extra cache table and setup command; database writes during attack; acceptable low-traffic admin scope |
| Site images public on save | Matches C05/A04 and operator expectations | No draft step; invalid upload handling must preserve old image; no per-image site gallery isolation |
| Manual backups | No automated infrastructure/cost | Data since last backup can be lost; restore requires discipline; media copy is separate |

### 19.2 Risk register

| Risk | Likelihood | Impact | Mitigation / owner |
|---|---|---|---|
| Hidden image remains accessible through an accidentally configured public media path or cache | Medium if deployment is careless | High (privacy) | Private storage refuses URLs; no media mapping in app; deployment checklist; tests for public endpoint; no-cache policy; Product Owner verifies web server config |
| XSS via rich text or editor output | Medium | High | `SanitizedHTMLField` + nh3 allowlist; template autoescape; security tests; no raw `|safe` on user input |
| Malicious/pathological upload (decompression bomb, executable disguised as image) | Medium | High | Size/type/decode/dimension limits; re-encode; no SVG; private root; no filename path; tests |
| Operator accidentally publishes an image/announcement | Medium | Medium | Gallery default hidden; explicit publish checkbox/badge; announcement active checkbox clear; confirmation for delete; no bulk silent publish |
| Image loss after DB restore | Medium | Medium | Document media paths and missing-file 404; re-upload fallback; manual media copy recommendation; restore drill |
| Login brute force | Low/medium | High | Throttle; no enumeration messages; strong password validators; technical admin reset; no public registration |
| Dependency/toolchain unavailable in sandbox | High (observed) | Blocks implementation | Report and request approved Python/Node/wheelhouse toolchain; do not install or bypass |
| Version drift / security patches | Medium | Medium | Exact pins; CI audit; LTS policy; documented maintenance PR |
| Unclear brand/assets/legal content delays frontend or launch | High | Medium | Explicit design/asset/legal approval gates; placeholders; no production content committed |
| Overexposing technical admin or operator permissions | Low | High | `is_staff=False` for operator; explicit permission checks; auth tests; no default accounts |
| Performance of many images through Django | Low/medium | Medium | Variants/srcset/lazy loading, 50-image test, no-cache/ETag; optional future X-Accel-Redirect after measurements |
| Image format rejection (HEIC) frustrates owner | Medium | Low/medium | Clear German format help; JPEG/PNG/WebP support; UX guidance; revisit if required by owner |
| Announcement time-zone boundary bug | Low | Medium | Query-time Europe/Zurich logic; boundary tests including DST; no cache |
| Gallery ordering race/foreign IDs | Low | Low | Server-side full-set validation and transaction; buttons plus JS |
| Lost/temporary access for owner (password) | Medium | Medium | Technical admin can reset; no email dependency; documented support path |
| SQLite write contention during simultaneous admin/public saves | Low | Low | Single editor; low traffic; database cache; monitor; PostgreSQL revisit if needed |

### 19.3 Open decisions and questions for the Product Owner

These are consequential items to resolve before or during the relevant work package. None is
silently assumed in code.

1. **Design and brand assets.** Supply final logo, brand colours, typography/licensing and
   reference visuals before frontend visual implementation. Confirm whether a self-hosted
   custom font is allowed (it would add a font/licensing decision; default is system font
   stack).
2. **Rich-text editor approach.** Accept the proposed minimal contenteditable toolbar + custom
   JS + nh3 allowlist, or request a mature editor library. The latter adds an external JS/CSS
   dependency and licensing/update review.
3. **Image limits and formats.** Confirm 15 MiB, 8,000 px/40 MP, JPEG/PNG/WebP only, 20 files
   per batch, and WebP output. HEIC/HEIF is not supported by the proposed lightweight stack;
   is that acceptable operationally?
4. **Gallery publication default.** Confirm new uploads start hidden and require an explicit
   publish action (proposed). Confirm whether a bulk "publish selected" action is desired.
5. **Announcements.** Confirm plain text (not rich text), required start/end dates, inclusive
   semantics in Europe/Zurich, default `is_active=True`, and ordering by start date. Clarify if
   an open-ended announcement without an end date is needed (not in current requirements).
6. **Directions provider.** Proposed address-derived Google Maps directions link (external,
   only on click). Confirm provider/privacy preference (e.g. Apple Maps/OpenStreetMap) and
   whether the link should be editable separately. The architecture prefers deriving from the
   central address to keep C03 consistent.
7. **Roles and accounts.** Confirm one `Redaktion` group and whether the operator account is
   singular. Confirm that technical admins use separate staff accounts and that password reset
   is admin-only.
8. **Hosting and operational choices.** Provider, persistent SQLite/media volume, TLS/proxy,
   log retention, backup location, domain/DNS migration and whether media should be included in
   a manual copy. These remain deliberately open.
9. **Toolchain provisioning.** Provide an approved Python 3.13 + pip + Node 22/npm environment
   and offline wheelhouse/npm cache for implementation, or approve a specific tool image. The
   current sandbox cannot run the required build/tests.
10. **Privacy statement content.** Who provides the final legal text, and which hosting logs,
    server logs, external maps link and cookie behavior must be described? The Product Owner/
    operator approves; the app only implements the described behavior.
11. **Initial content and placeholders.** Confirm whether the operator will enter all texts
    before launch, or whether clearly marked placeholders should remain in the first deployment.
12. **License/rights.** Confirm publication rights for logo, brand assets, existing texts and
    photos. The code license is AGPL-3.0; asset rights are separate.
13. **Redirects/domain.** Confirm the old domain's exact paths and that the listed redirects
    are complete; confirm the final privacy URL is `/datenschutz/`. The table in 8.1 is treated
    as authoritative for the paths given.
14. **Admin URL and operator URLs.** Proposed `/dashboard/` and `/anmelden/`; confirm no
    requirement for German URL paths or a particular prefix.
15. **Session lifetime / password policy.** Proposed 12-character minimum and a configurable
    session age; confirm if a shorter idle timeout is required for the operator.

### 19.4 Requirements clarifications noted

- Section 5.3 says "Kontakt und Titelbild" includes company name, address, phone and title
  image; the architecture centralizes contact in `SiteSettings` and the title text in
  `SectionContent(title)`, with image slots separate. This satisfies the stated fields but the
  exact form grouping may be adjusted during UI review.
- Requirement G11 says images must be explicitly approved; the architecture applies this to
  gallery images, while central site images publish on successful replacement because C05/A04
  explicitly require replacement to appear after saving. If the Product Owner wants an explicit
  publish checkbox for site images too, that is a change to the flow and should be decided
  before WP-06.
- Requirement M03/M05 can be met without a background job; the architecture chooses query-time
  filtering. If the Product Owner expects announcements to change while a page is open without
  reload, that would require client polling and is outside the stated scope.
- NF03 has no numeric target; the architecture defines qualitative checks and defers a hard
  performance budget until hosting/design are chosen.
- The requirement table 8.1 lists `/impressum` as redirecting to the legal page; the new legal
  page can use `/impressum/` directly. Tests will cover both slash forms.
- The requirement's "Rich-Text-Editor" does not specify a library. The decision is documented in
  section 8 and listed above for approval.

### 19.5 Definition of Done alignment

Implementation work packages in `docs/ROADMAP.md` reference requirement IDs and require tests
and Product Owner review. The architecture is not implemented until the Product Owner accepts
this document and its open decisions. No production deployment, merge, or hosting action is
authorized by this planning deliverable.

---

## Appendix A – Requirement coverage summary

| Area | Requirements | Architecture location |
|---|---|---|
| Public site and navigation | F01–F05, F07, F08, F10, F11 | Sections 5, 13 |
| Public gallery | F06, G10 | Sections 5, 10 |
| Announcements public | F09 | Sections 5, 11 |
| Dashboard/auth | A01–A09 | Sections 6, 7 |
| Editorial content and rich text | C01–C06 | Sections 4, 6, 8 |
| Media | G01–G11, S07, S08 | Section 9, 10 |
| Notices | M01–M05 | Section 11 |
| Non-functional | NF01–NF12 | Sections 1, 9, 13, 15–18 |
| Security | S01–S12 | Sections 7, 9, 12, 15 |
| Ops/backup | 12, NF12 | Sections 17, 18 |
| Legacy URLs | 8.1, NF09 | Section 5.4 |

The roadmap maps every MUST requirement to at least one work package and acceptance test.
