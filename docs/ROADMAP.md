# CoiffeurImpuls – Implementation Roadmap

**Status:** Revised proposal for Product Owner approval, no implementation started
**Date:** 2026-12-29
**Related documents:** [`ARCHITECTURE.md`](ARCHITECTURE.md), [`REQUIREMENTS.md`](REQUIREMENTS.md)
**License:** AGPL-3.0

This roadmap splits the approved scope into small, logically ordered work packages. Each work
package is intended to become one pull request, with its own review and test run. It does not
authorize implementation by itself. The Product Owner must approve this roadmap and resolve the
decision points below before the affected work begins.

No work package adds features outside `REQUIREMENTS.md`. Work packages are deliberately
ordered so that each can be reviewed against a small requirement subset and merged without
waiting for unrelated UI work.

---

## 0. Sequencing principles

1. **One work package, one PR.** Do not combine unrelated content, media, public UI and
   infrastructure changes. If a work package turns out larger than reviewable, split it before
   implementation and update this roadmap.
2. **Tests belong to the PR.** NF07 and S12 require automated tests for central functions and
   security boundaries in the same PR that adds the behavior. No package is "tests later".
3. **No implementation before architecture approval.** This document and `ARCHITECTURE.md` are
   planning deliverables. They add no application code.
4. **No production access, no real data.** All tests use synthetic text and generated images.
   Production credentials, customer photos, databases and backups never enter the repository.
5. **No merging or deploying by Clawron.** Each PR is reviewed and merged by the Product Owner.
6. **Dependencies are explicit.** A work package starts only after its listed dependencies are
   merged or a documented parallel exception is approved. Frontend visual work waits for design
   approval.

### 0.1 Phase overview

| Phase | Work packages | Outcome |
|---|---|---|
| 0 – Prerequisites | None (Product Owner gates) | Architecture approval, design/brand sign-off, verified sandbox, decisions |
| 1 – Foundation | WP-01, WP-02, WP-03 | Runnable Django repository, content models/admin, auth and dashboard shell |
| 2 – Editorial capabilities | WP-04 to WP-09 | Private image pipeline, text/image editing, gallery, announcements |
| 3 – Public site | WP-10, WP-11, WP-12 | One-pager, legal pages, SEO/redirects, public gallery and announcements |
| 4 – Hardening and acceptance | WP-13, WP-14 | Production configuration, deployment/backup docs, integration QA |

### 0.2 Dependency graph

```mermaid
flowchart LR
  WP01["WP-01<br/>Baseline and CI"] --> WP02["WP-02<br/>Content models and Admin"]
  WP01 --> WP03["WP-03<br/>Auth, roles, dashboard shell"]
  WP02 --> WP03
  WP01 --> WP04["WP-04<br/>Media pipeline and delivery"]
  WP02 --> WP04
  WP03 --> WP04
  WP03 --> WP05["WP-05<br/>Dashboard text editors"]
  WP02 --> WP05
  WP03 --> WP06["WP-06<br/>Central image replacement"]
  WP04 --> WP06
  WP03 --> WP07["WP-07<br/>Gallery management"]
  WP04 --> WP07
  WP07 --> WP08["WP-08<br/>Gallery ordering"]
  WP02 --> WP09["WP-09<br/>Announcements editor"]
  WP03 --> WP09
  WP02 --> WP10["WP-10<br/>Public one-pager and legal"]
  WP04 --> WP10
  WP05 --> WP10
  WP06 --> WP10
  WP10 --> WP11["WP-11<br/>Public gallery and lightbox"]
  WP07 --> WP11
  WP08 --> WP11
  WP10 --> WP12["WP-12<br/>Public announcements"]
  WP09 --> WP12
  WP10 --> WP13["WP-13<br/>Security, deployment, backup docs"]
  WP11 --> WP13
  WP12 --> WP13
  WP13 --> WP14["WP-14<br/>Integration and acceptance QA"]
```

WP-04 now depends on WP-03 for the shared authentication/permission framework used by staff
preview and Django Admin image forms; it does not implement its own auth. WP-05 can run in
parallel with WP-04 once WP-02/WP-03 exist. WP-06, WP-07 and WP-09 can run in parallel after
their dependencies. WP-10 needs the content, media and editing foundations, but not the gallery
ordering work. WP-11 and WP-12 integrate their modules into the home page. The work-package
sequence and numbering are unchanged from the approved structure.

---

## 0.3 Prerequisites and Product Owner gates

These are not implementation PRs, but they block the listed work packages.

| Gate | Decision or input | Blocks |
|---|---|---|
| G1 | Approve `ARCHITECTURE.md` and this roadmap | All implementation |
| G2 | Final layout approval and original Impuls logo/brand assets, with publication rights; preliminary dark public palette and light dashboard direction are confirmed | Final visual implementation in WP-10 (and final styling of WP-05/06/07) |
| G3 | Confirm the remaining open decisions in section 0.5 (upload limits, gallery default, announcements, directions, roles, final design) | Affected work packages named there |
| G4 | Verified sandbox image `clawron-sandbox-web:v2.1` is provisioned; WP-01 must perform project-specific installation and verification | WP-01 and all test/build execution |
| G5 | Confirm final legal/privacy wording and approved editorial placeholders or content | Production launch, not necessarily PR merge; WP-10 can use marked placeholders |
| G6 | Confirm hosting, persistent storage, TLS/proxy and manual backup location | WP-13 finalization and production deployment |

The sandbox is verified as `clawron-sandbox-web:v2.1` (Python 3.13.5, pip 26.3.1, Node
24.24.0 LTS, npm 11.21.3, Git 2.47.3, Debian 13 ARM64; Python/pip/Node/npm on standard PATH).
The approved Python lockfile and npm catalogue are available; infrastructure-level smoke
tests were completed by the platform.
Infrastructure verification does not replace WP-01's project-specific install, system
checks, builds, migration and test evidence. Deployment remains independent of this sandbox
and of any hosting provider.

### 0.4 Assumptions used for sequencing

- One `Redaktion` group and one operator account initially; technical administration uses
  separate staff/superuser accounts.
- Gallery uploads start hidden; central site images publish when their replacement is saved.
- Announcements are plain text, require both dates, default active, and use inclusive
  `Europe/Zurich` dates.
- Public images are delivered through Django after a publication check; no public media root.
- Tailwind output is committed; production does not need Node.
- Quill 2 is the rich-text editor and is served locally; `django-axes` protects both login
  surfaces; upload requests are limited to five files and a 40 MiB aggregate payload.
- A08 remains SHOULD (confirmed by the Product Owner; not reclassified as MUST).
- The public site is fully responsive; the editorial dashboard is primarily desktop. NF02
  still requires no broken layout at the checked viewports, but specialized smartphone
  optimization of the editor/upload workflow is not mandatory (A08 SHOULD).
- Merging a work-package PR confirms that work package only; it does not authorize starting
  the next work package. Each package needs its own approval.
- The project will be reviewed in PRs on `main`; each work package branches from the latest
  approved `main`.

### 0.5 Decisions and confirmations for affected packages

Questions are repeated in `ARCHITECTURE.md` section 19.3; these are the ones that affect scope or
acceptance.

| Decision | Proposed default | Affects |
|---|---|---|
| Rich-text editor | Quill 2, local assets, restricted toolbar + `nh3` server/render sanitization (confirmed) | WP-02, WP-05 |
| Login protection | `django-axes` on dashboard and Django Admin login; five failures, cooldown, admin reset (confirmed) | WP-03 |
| Upload formats/limits | JPEG/PNG/WebP, 15 MiB per file, 8,000 px/40 MP, **5 files per batch**, 40 MiB aggregate request, WebP variants (confirmed) | WP-04, WP-07 |
| Gallery publication | New uploads hidden; explicit publish; optional batch publish action | WP-07 |
| Site image publication | Save/replace = public; explicit confirmation via save | WP-06 |
| Announcement formatting/default | Plain text; both dates required; end >= start; active default true; order by start date | WP-02, WP-09, WP-12 |
| Directions link | Address-derived external Google Maps directions link, only on click | WP-10 |
| Brand/design | Preliminary dark public-site palette and light dashboard direction confirmed; original logo supplied outside Git; system fonts by default | WP-05, WP-06, WP-07, WP-10, WP-13 |
| Roles | One editor group; operator not staff; separate technical admins | WP-03 |
| Toolchain | Verified sandbox and approved offline wheelhouse/npm catalogue; project-specific install remains WP-01 | WP-01 |
| URLs | `/dashboard/`, `/anmelden/`, `/impressum/`, `/datenschutz/`; anchors from section 5 | WP-10 |
| Media backup | Database backup manual; media copy manual/optional; no automated backup | WP-13 |

Confirmed by the Product Owner: Python 3.13 / Django 5.2 LTS / SQLite / Django Templates /
Tailwind / Django Auth custom dashboard / separate technical Admin / Quill / nh3 with
render-time protection / django-axes on both login endpoints / private media with server-side
publication checks / five upload files per request / manual backups / no hosting provider /
protected assets outside public Git / unchanged work-package sequence and numbering / A08
remains SHOULD.

---

## 1. Work packages

### WP-01 – Repository, development baseline and CI

**Objective:** Establish a minimal, runnable Django project with pinned tooling, a local
Tailwind build, a shared base template and CI, without implementing site features.

**Scope**
- Create the Django project (`config/`), `manage.py`, app placeholders and the documented
  project layout.
- Split settings into base/dev/test/prod with environment parsing. The production module
  must fail closed from the beginning (no insecure fallbacks for secret/debug/host/path/cookie
  requirements); WP-13 remains final production hardening. Add `.env.example` with placeholders
  only and update `.gitignore` for private media, local databases, backups, `static/brand`,
  `node_modules`, temporary `.npm-cache` copies, virtualenvs and local logs.
- Add exact-pinned `requirements.txt` (Django 5.2.20, Pillow 13.0.0, nh3 0.3.8, django-axes
  9.1.1, asgiref 3.14.0, sqlparse 0.6.1) and `package.json`/`package-lock.json` (tailwindcss
  4.3.5, `@tailwindcss/cli` 4.3.5, quill 2.0.3). Document offline installation from the
  approved wheelhouse/npm catalogue. Initial project npm install uses
  `npm install --offline --save-exact` with the approved flags and commits the resulting
  `package-lock.json`; subsequent clean installs and CI use `npm ci --offline` from that
  committed lockfile. Do not assume dev/audit tools; if a CI audit tool is approved, its
  availability is a separate CI prerequisite.
- Activate the approved `django-axes` baseline for Django Admin login before WP-02 exposes
  any Admin content. WP-03 completes the custom dashboard login integration and full tests.
- Add Tailwind source (`assets/css/input.css`), the build command and committed
  `static/css/app.css`; add a base HTML template with the skip link and static references.
  Add the local Quill vendor copy/license step (`npm run build:vendor`) for `static/vendor/quill/`.
- Add a Django test smoke test, README setup/run instructions, and GitHub Actions for tests,
  CSS/Quill asset freshness, system checks and dependency security audit where the approved
  CI environment provides an audit tool. CI uses Python 3.13.5, Node 24.24.0 LTS and npm
  11.21.3, installs from the committed npm lockfile and runs the same Tailwind/Quill build
  commands as the sandbox.
- Establish the `Redaktion` group permission plan (implementation of group creation lands in
  WP-03 if it needs auth models).
- No public sections, forms, image handling, dashboard or business rules.

**Requirement IDs:** NF06, NF10, NF11, NF03 (delivery foundation), S01, S02, S04 (fail-closed
production settings), S06 (baseline Axes), S10, S11, 10.3. Also supports NF07 and the
dev-environment requirements of section 10.3.

**Dependencies:** None. The verified sandbox prerequisite G4 is complete; WP-01 performs the
project-specific installation and verification.

**Deliverables**
- Runnable repository skeleton and settings modules.
- Pinned dependency files, Tailwind build output and base template.
- README with environment, install, migrate, run, test and CSS-build commands.
- CI workflow covering tests, checks, CSS freshness and dependency audit.
- Quill vendor asset freshness and license notice checks, plus offline cache/version
  verification in the implementation environment.
- Production settings fail-closed unit tests, baseline django-axes Admin protection, and
  project-specific evidence that the approved wheelhouse/npm lockfile installs offline.
- `.env.example` containing only placeholders; `.gitignore` updates.

**Acceptance criteria**
- A clean environment can install from the pinned files using the approved cache and boot the
  project with `python manage.py check`.
- `pip install` from `/wheelhouse` and `npm ci --offline` from a workspace copy of the approved
  npm cache succeed with the exact approved versions; no unapproved package or version is used.
- Django Admin login is protected by django-axes before any content model is registered in
  WP-02, and production settings fail closed on missing/insecure values.
- The smoke test passes under `python manage.py test`.
- `npm run build:css` reproduces committed `static/css/app.css` exactly; CI fails on drift.
- `npm run build:vendor` reproduces the committed Quill assets/license; no CDN reference is
  present in templates.
- CI uses the same toolchain line, runs `npm ci --offline` from the committed
  `package-lock.json`, and verifies generated assets match the committed files.
- Repository contains no secrets, database, private media, customer photos or generated
  artifacts outside the intended committed CSS.
- The baseline contains no unapproved editorial features.

**Required tests**
- Django system check and a smoke test that the base template renders.
- CI test for CSS build freshness.
- Test settings isolation: test database and temporary private media root.
- `python manage.py check --deploy` is run in a CI job with production-like dummy values;
  warnings are recorded for handling in WP-13.
- Dependency security audit runs in CI if an approved audit tool is available; otherwise the
  external audit requirement is documented and not silently skipped.
- CI verifies CSS and Quill vendor output freshness.
- Production settings unit tests cover missing/insecure required values; baseline Axes
  Admin login protection and project-specific offline install are tested.

**Known risks**
- Committing generated CSS can drift; the CI freshness check is mandatory.
- Quill 2.0.3 has a known XSS advisory accepted for development only; project-specific
  client-side tests and production reassessment are required (see WP-05/WP-13/WP-14).
- Approved dependency versions must not be upgraded automatically; any version change
  requires Product Owner approval and security review.

---

### WP-02 – Core content models and standard Django Admin

**Objective:** Model and protect the fixed editorial content so technical administrators can
manage it through Django Admin, with no owner dashboard or public rendering yet.

**Scope**
- `content` app with `SiteSettings` (singleton), `SectionContent` (fixed keys), `LegalPage`
  (fixed keys) and `Announcement` (title, plain body, dates, active).
- Data migration creating singleton rows, fixed section keys and legal keys. The three
  `SiteImage` slot rows are created in WP-04.
- The shared `nh3` allowlist service and sanitizer configuration for rich-text fields; allowed
  tags and attributes as in `ARCHITECTURE.md` section 8. A `SanitizedHTMLField` may normalize
  writes, but it is not treated as complete protection; the render-time rich-text tag is added
  in WP-05.
- Model validation: singleton, announcement `end_date >= start_date`, required fields, fixed
  choices; admin registration and admin forms using the shared sanitizer.
- Contact/phone/directions helper functions in `content.services` with tests (phone normalization
  for Swiss display numbers and address-derived directions URL generation).
- Model/admin tests and database constraints.

**Requirement IDs:** C01 (model support), C02, C03 (central settings/helpers), C04 (hours field),
C06 (legal model), A09 (content management in Admin), M01, M02, S05 (server-side HTML
sanitization), NF06, NF07, S12 (sanitizer tests).

**Dependencies:** WP-01.

**Deliverables**
- Content models, migrations, constraints and admin registrations.
- Sanitized rich-text field and tests for the allowed subset and XSS vectors.
- Data migration/create helper for fixed content rows; no users, no default passwords.
- Phone/address helper tests.
- Admin forms that use the same sanitization path.

**Acceptance criteria**
- A technical administrator can edit site settings, fixed sections, legal pages and
  announcements in `/admin/`.
- Empty section/legal rows exist with stable keys; no unapproved salon content is seeded.
- Invalid announcement date ranges are rejected at form/model/database level with a clear
  German message.
- Stored rich text contains only the allowlisted tags; `<script>`, event handlers, `javascript:`
  links, iframes, styles and unknown HTML are not present after saving.
- No user account or password is created by migrations.

**Required tests**
- Model validation and constraints (singleton, date order, required keys).
- Sanitizer allowlist and malicious-input cases.
- Admin login as a technical superuser can edit content; anonymous cannot.
- Data migration creates fixed rows once and is reversible/safe on an empty database.
- Phone normalization and address formatting cases (Swiss leading zero, `+41`, punctuation,
  missing/invalid input).

**Known risks**
- `nh3` wheel availability for the sandbox's Python/architecture must be verified under G4.
- Rich-text admin fields show raw HTML; that is acceptable for technical admins, but the same
  sanitizer is enforced on form/service writes and again at render, not assumed to cover every
  ORM write path.
- Model field choices and seed keys become migration dependencies for later packages.

---

### WP-03 – Authentication, roles and dashboard shell

**Objective:** Protect a German-language editor dashboard with Django Auth, establish the
operator/technical-admin separation, and provide the navigation shell and permission framework.

**Scope**
- `accounts` app using Django Auth and `django-axes`: login page, POST logout, login/logout
  URLs, German messages, session settings, and Axes integration for both the dashboard login
  and the standard Django Admin login.
- `Redaktion` group creation via data migration or idempotent management command with explicit
  model permissions (no users created); document technical-admin user setup.
- `django-axes` configuration: five failures, one-hour cooldown, reset-on-success, combined
  username+IP lockout (with the exact pinned-version parameter syntax tested), generic German
  lockout response, trusted-proxy/client-IP handling, and documented management-command
  recovery (`axes_reset`/username-IP reset). No custom throttle, cache table, Redis, WAF or
  hosting-provider dependency.
- Complete the WP-01 baseline Axes integration for the dashboard login; Django Admin login is
  already protected before WP-02. Document that the approved tree has no optional
  `django-ipware`, that Axes uses `REMOTE_ADDR`, and the resulting proxy/IP limitation.
- Set `AXES_DISABLE_ACCESS_LOG=True` and leave `AccessFailureLog` disabled; document the
  attempted-username/IP/user-agent retention and manual reset/cleanup commands.
- `dashboard` app shell: base template, German navigation labels, header/logout, success and
  error message rendering, permission mixins/decorators, index page, protected placeholder
  routes for later sections.
- Ensure operator accounts have `is_staff=False`; confirm `/admin/` remains staff-only and
  include no operator links to it. Add noindex headers/robots rules for dashboard.
- Tests for authz matrix, CSRF, Axes protection on both login URLs, cooldown/reset and logout.

**Requirement IDs:** A01, A02, A03 (navigation shell), A05 (message foundation), A06, A09
(users/technical admin separation), S03, S06, S12, NF01.

**Dependencies:** WP-01, WP-02. The group permissions refer to content models from WP-02.
`django-axes` 9.1.1 is in the approved WP-01 runtime requirements; no `django-ipware` extra is
installed.

**Deliverables**
- Authentication views/templates and protected dashboard shell.
- `Redaktion` group/permissions and setup documentation; no default users.
- `django-axes` settings, lockout template/messages, proxy/client-IP configuration and tests
  for both login surfaces; recovery commands documented.
- Documented retention/limitations for AccessAttempt records and the `REMOTE_ADDR` fallback.
- Permission mixins/decorators used by all later dashboard views.
- Admin separation tests and dashboard noindex headers.

**Acceptance criteria**
- Anonymous access to `/dashboard/` and every protected route redirects to login without
  exposing content; POST mutations without authentication do not change data.
- An editor in `Redaktion` can access the shell; a non-editor authenticated user receives 403.
- The operator cannot load `/admin/` or manage users; technical staff can.
- Logout via POST invalidates the session; a later dashboard request redirects again.
- Repeated failed logins on `/anmelden/` and `/admin/login/` are limited by `django-axes`
  with generic German messages; successful login resets the attempt history; cooldown and
  technical-admin reset restore access.
- Client IP handling honors configured trusted proxies only; spoofed `X-Forwarded-For` does not
  bypass the lockout. Because no `django-ipware` package is approved, `REMOTE_ADDR` behavior
  and the reverse-proxy limitation are documented and tested. No cache table or external WAF
  is required.
- CSRF-protected mutations reject requests without a valid token.

**Required tests**
- Anonymous/authenticated/editor/technical-admin matrix across shell and mutation endpoints.
- CSRF enforcement test with `enforce_csrf_checks=True`.
- django-axes tests: lockout on each login URL, same key across dashboard/Admin, cooldown
  expiry, reset-on-success, reset command/recovery, generic messages and no user enumeration.
- Client-IP tests: direct REMOTE_ADDR and forwarded-header cases confirm no unapproved header
  trust or lockout bypass.
- Retention tests/checks: AccessLog disabled, failure log disabled, AccessAttempt cleanup/reset
  documented; no background cleanup is introduced.
- Session invalidation after logout.
- `/admin/` access control for operator vs staff.
- Axes migrations are applied by `migrate`; test settings exercise the same backend and a
  test-specific threshold/cooldown where needed. No cache table setup.

**Known risks**
- django-axes behavior and management-command names depend on the pinned release; verify them
  against the approved wheel metadata and record the exact version.
- The approved tree has no `django-ipware`; Axes uses `REMOTE_ADDR`, so behind a reverse proxy
  client IPs may be indistinguishable. This username/IP limitation is documented; adding a
  client-IP package or callable requires PO approval.
- Group permissions must be updated whenever new models are added; permissions are explicit.
- No email path means technical-admin password resets must be documented; recovery from a
  lockout is also documented as a server-side command.

---

### WP-04 – Private image pipeline, storage, delivery and site-image slots

**Objective:** Implement secure upload processing and private image delivery, including the
three central site-image slots, so no image can be fetched anonymously unless it is public.

**Scope**
- `media_assets` app with `MediaAsset`, `ImageVariant` and `SiteImage` models/migrations.
- Private storage class with `url()` disabled; limits and formats as settings; processing
  service using Pillow (max five files and 40 MiB aggregate per request, size, format, decode,
  pixel limits, EXIF transpose, strip metadata, re-encode, master and variants, sequential
  processing, temporary-file cleanup on failure).
- Publication policy helper for site images; public media view
  `/medien/<public_id>/<variant>/`; staff preview view; 404/nosniff/no-cache headers. The
  publication check runs before any conditional request evaluation, so hidden/deleted assets
  never return 304.
- Admin registration for media/site images with upload through the shared service; no raw file
  submission path.
- Extend the `Redaktion` group permissions for the new `media_assets` models in the same
  package; do not leave new models accessible only to technical admins.
- Route image replacement, individual deletion and bulk deletion through the shared media
  service, including Django Admin `delete_model`/`delete_queryset`/bulk actions; Admin must
  not perform a direct ORM/file delete that bypasses service cleanup and feedback.
- Manual `cleanup_orphan_media` management command (dry-run default, safety age, final
  masters/variants only) and logged handling of filesystem deletion failures.
- Set Django's built-in `DATA_UPLOAD_MAX_NUMBER_FILES` as an additional low-effort multipart
  file-count safeguard alongside the application 5-file limit; do not add custom streaming
  upload handlers, queues, workers or extra infrastructure solely for limits.
- Data migration for the three `SiteImage` slots.
- Tests for validation, variants, metadata, policy, direct URL, conditional requests,
  deletion/cleanup and orphan cleanup.

**Requirement IDs:** C05 (backend), G01 (upload engine), G08 (alt/decorative fields for central
images), G09, G11 (publication policy foundation), S07, S08, S12, NF03 (image performance),
NF07.

**Dependencies:** WP-01, WP-02, WP-03. WP-04 relies on WP-03's Django Auth/permission
framework for staff preview and Django Admin image forms; it does not implement its own
authentication. Gallery publication will be added in WP-07; WP-04 implements site-image policy
and the extension point.

**Deliverables**
- Private media models, processing service, limits and storage.
- Public delivery and authenticated staff preview with tests.
- Orphan-cleanup management command and release notes for filesystem-cleanup failures.
- `Redaktion` permission migration for media models; shared-service Admin delete/replace
  hooks.
- Site-image slot data and admin integration; no dashboard upload UI yet.
- README/config documentation for private media root and limits.

**Acceptance criteria**
- JPEG, PNG and WebP uploads are accepted; SVG, HTML/executable content, oversized and
  undecodable files, more than five files and aggregate-oversize requests are rejected with
  German errors.
- Valid files produce sanitized WebP master and variants with expected dimensions and no EXIF/
  GPS metadata, using generated filenames under the private root.
- An unreferenced or hidden asset is not publicly servable; a referenced site image is
  servable; a direct private file path has no public URL.
- Public delivery returns 404 for missing/unpublished assets and 200 with no-cache/ETag headers
  for public ones; after a public ETag has been issued, hiding/deleting the asset makes a
  conditional request return 404 rather than 304. Staff preview requires login/permission.
- Admin cannot bypass processing by editing a raw file field.
- Failure cleanup removes temporary files and leaves existing slots unchanged; a failed
  filesystem unlink is logged and the manual orphan-cleanup command is safe/documented.
- If physical file deletion fails during replacement, individual delete or Admin bulk delete:
  public access is revoked immediately, the editor sees feedback that physical cleanup is
  incomplete, and no UI/message claims complete physical deletion. The manual recovery
  procedure is documented and the orphan command is available. No scheduled job/worker exists.
- Django Admin individual and bulk deletion and every replacement path use the shared media
  services; tests prove there is no bypass.

**Required tests**
- Pillow-generated synthetic image cases for formats, sizes, dimensions, decompression limit,
  orientation and metadata stripping; five/six-file and aggregate-size cases.
- Variant generation/no-upscaling and deterministic sizes.
- Public URL policy for site image, unpublished asset, missing file and invalid variant;
  conditional `If-None-Match` after hide/delete is 404, never 304.
- Staff preview permission.
- `Redaktion` gains the media model permissions in the migration; a non-editor authenticated
  user remains denied.
- Private storage refuses `.url`.
- File cleanup on validation failure and deletion after commit; no variant left behind; orphan
  cleanup dry-run/safety-age behavior and file-deletion-failure log case.
- Admin individual and bulk deletion tests use the shared service; a forced unlink failure
  returns incomplete-cleanup feedback and leaves the image non-public; `DATA_UPLOAD_MAX_NUMBER_FILES`
  and application aggregate/count limits are tested.

**Known risks**
- Application-delivered images are not long-cached; re-evaluate only after host/performance
  measurements.
- Processing is synchronous; five-file/40 MiB limits and sequential decode protect a small VPS.
- Filesystem deletion can fail independently of the database delete; the public result is
  still withdrawn, and the manual orphan-cleanup command is required for physical recovery.
- If Admin deletion paths are not routed through the service, bulk delete could bypass
  cleanup/feedback; tests and ModelAdmin overrides are mandatory.

---

### WP-05 – Dashboard text editors and rich-text component

**Objective:** Give the operator usable German forms for all text content, contact data, opening
hours, legal pages and the limited rich-text editor, with direct publishing and safe errors.

**Scope**
- Dashboard views/forms for `SiteSettings` contact data, `SectionContent` fields (title,
  welcome, hier & jetzt, impulse intro, Wann & Wo), `LegalPage` and the fixed section mapping.
- Quill 2 rich-text component with locally served JS/CSS and a restricted toolbar: bold,
  italic, ordered list, unordered list and links; semantic HTML synchronization to the form;
  accessible labels/keyboard; no-JS textarea fallback. No CDN or external runtime service.
- Assess Quill 2.0.3 CVE-2025-15056 against this restricted integration; add client-side XSS
  regression tests and do not rely solely on server-side `nh3`. Do not change the approved
  Quill version without PO approval.
- Server-side validation and sanitization remain authoritative; add the shared `rich_text`
  template tag that re-sanitizes on every render (not only form/model write paths); German
  success/error messages, form error focus, direct publish, no draft state.
- Link editor's safe URL handling; multiline hours/title fields; contact centralization.
- Tests for forms, permission checks, invalid-input preservation, sanitizer integration,
  Quill/unsafe-storage bypass paths and Quill formatting preservation across repeated
  edit/save/reload cycles. Public rendering tests of stored rich text are completed in WP-10.

**Requirement IDs:** C01, C02, C03, C04, C06, A03, A04, A05, A08, S05, S12, NF01, NF04, NF07.

**Dependencies:** WP-02, WP-03.

**Deliverables**
- Dashboard pages/forms for all textual/contact/legal content.
- Quill integration with local assets/license and the shared render-time rich-text tag.
- German labels, validation messages and redirects; dashboard navigation links for each section.
- No image upload/replacement controls (WP-06) and no public templates (WP-10).

**Acceptance criteria**
- The operator can edit every text configured for the fixed sections and legal pages, save,
  and see the changed stored content on the next read; no deploy or review step exists.
- Invalid form submissions do not alter existing stored content and show understandable German
  errors linked to the field.
- Rich text renders only the allowed subset; dangerous markup is removed even when submitted
  directly, not just through the editor JS.
- A malicious value written via `bulk_update`, `update()`, an F expression, raw SQL, fixture
  loading or a management command is cleaned again by the render tag and does not execute in
  the dashboard; public template rendering tests are completed in WP-10.
- The phone/address edits update central values; the saved phone yields a valid `tel:` link
  through the helper.
- Hours line breaks are preserved in stored text.
- The dashboard forms do not break layout at 360/768/1440 px (NF02); specialized smartphone
  editor/upload optimization remains SHOULD (A08) and is not a release blocker. Keyboard focus
  and labels are present.

**Required tests**
- Form save for each section and legal page; success message/redirect behavior.
- Unauthorized/non-editor POST rejected; editor POST allowed.
- Invalid input preserves prior DB values.
- XSS payloads through the form and raw POST are sanitized.
- Sanitizer regression tests cover bulk/raw/F-expression/fixture-like storage bypasses and
  confirm the dashboard render uses the shared `rich_text` tag; public template tests are
  completed in WP-10.
- Hours and title/heading escaping; contact helper consistency.
- Manual Quill keyboard/accessibility and browser compatibility checks (current Chrome,
  Firefox, Safari, Edge; mobile Safari/Chrome at 360 px); document fallback behavior.
- Quill CVE-2025-15056 integration assessment and client-side XSS regression tests; Quill
  formatting survival across repeated edit/save/reload.

**Known risks**
- Quill's browser behavior, toolbar accessibility and `getSemanticHTML()` output require manual
  compatibility checks; server and render-time sanitization remain the security boundary.
- Quill 2.0.3 has a known XSS advisory (CVE-2025-15056); it is development-only accepted until
  the integration assessment and production reassessment are recorded.
- Quill assets are an extra pinned JavaScript/CSS dependency and must be license-noticed and
  copied locally from the approved npm cache.
- Visual styling may need adjustment after G2.

---

### WP-06 – Central image replacement in the dashboard

**Objective:** Let the operator replace the title, salon and portrait images with clear
feedback, alt text and strict preservation of the current image on failure.

**Scope**
- Dashboard forms/views for the three `SiteImage` slots using the WP-04 `media_assets` service.
- Image preview, alt text and decorative checkbox; validation that non-decorative images need
  alt text; clear German help and errors.
- Replace flow that processes the new upload before changing the slot; old asset cleanup only
  after successful replacement; error preserves old image.
- Reuses the WP-04 conditional-delivery and orphan-cleanup rules; a failed unlink is logged
  and does not make the old asset publicly reachable.
- Direct publish on save (C05/A04); public URL policy for old/new assets.
- NF02 no-broken-layout behavior at 360/768/1440; specialized smartphone upload optimization
  remains A08 SHOULD, not a release blocker.

**Requirement IDs:** C05, G08, A04, A05, A08, S07, S08, S12, NF01, NF03.

**Dependencies:** WP-03, WP-04.

**Deliverables**
- Dashboard image forms for title/salon/portrait; alt/decorative handling.
- Shared upload/replace service integration with site slots.
- Tests for successful replacement, invalid upload rollback and file cleanup.

**Acceptance criteria**
- A valid replacement appears in the site image slot immediately after save; the old asset's
  public URL returns 404 and its files are removed after commit.
- An invalid/oversized/undecodable upload shows a German error and the old image remains in the
  slot and in public delivery.
- Alt text is required unless decorative; public templates can render the stored alt state.
- Only the editor permission can perform the replacement; anonymous/non-editor POSTs fail.
- The replacement form has no broken layout at 360/768/1440 px (NF02); specialized
  smartphone upload optimization is SHOULD (A08), not a release blocker.

**Required tests**
- Valid replace: new 200, old 404, database slot updated, variants present.
- Old asset conditional request with its former ETag returns 404, never 304.
- Invalid replace: old remains 200 and slot unchanged; no new public asset.
- Permission and CSRF cases.
- Alt validation and decorative rendering.
- File cleanup after replacement; no orphan variants; failed-deletion log/cleanup path.

**Known risks**
- Site images become public immediately; clear UI text must make that explicit.
- Upload/replace is a filesystem + DB transaction; tests must cover rollback/cleanup behavior.

---

### WP-07 – Gallery management: upload, overview, visibility, alt text, deletion

**Objective:** Implement gallery items and the owner-facing management list, with safe
uploads, hidden-by-default publication and permanent deletion.

**Scope**
- `gallery` app with `GalleryItem` model/migration/admin; link asset OneToOne and internal
  ordering fields; extend media publication policy to include published gallery items.
- Extend the `Redaktion` group permissions for gallery models in this package, and route
  Django Admin gallery deletion (individual and bulk) through the shared media service.
- Dashboard gallery list with thumbnails, visible/hidden badges, alt text, edit and delete.
- Multiple-file upload form (G02) limited to five files and 40 MiB aggregate, processed
  sequentially through `media_assets`, with batch validation/all-or-nothing, temporary-file
  cleanup, default hidden and explicit publish checkbox (G11).
- Per-item publish/hide mutation; publish/hide POST endpoints; staff preview; direct public
  URL becomes 404/200 accordingly.
- Delete confirmation page and POST; service deletes item, asset and variants (G07).
- Tests for uploads, visibility, deletion, direct URLs and permissions.

**Requirement IDs:** G01, G02, G03, G06, G07, G08, G11, A04, A05, A08, S07, S08, S12, NF07.

**Dependencies:** WP-03, WP-04.

**Deliverables**
- Gallery model, admin and management UI, upload/visibility/delete actions.
- Publication policy for gallery items and tests.
- German labels, status badges and help text explaining hidden images.

**Acceptance criteria**
- The list shows a preview and status for each image; at least one visible/hidden item can be
  distinguished by text.
- Up to five files are accepted in one request within the aggregate limit; a sixth file, an
  aggregate-oversize request or an invalid file gives a clear error and does not partially
  create a batch; temporary files are removed.
- New items default to hidden; the publish checkbox is visible and explicit. Only published
  items are publicly served; hiding returns 404 at the previous public URL while staff preview
  remains available.
- Alt text can be saved; decorative items are labelled. Non-decorative missing alt gets a
  German validation error and does not save.
- Delete requires confirmation and removes management record, public display, master and all
  variants.
- Unauthorized users cannot upload, hide, publish, edit or delete.
- If physical file cleanup fails, public access is immediately revoked and the UI reports
  incomplete physical cleanup rather than claiming complete deletion; the manual recovery
  procedure is documented.
- Gallery forms have no broken layout at 360/768/1440 px (NF02); specialized smartphone
  editing/upload optimization remains SHOULD (A08), not a release blocker.

**Required tests**
- Model/service creation, unique asset link, publication policy.
- Upload single/multiple valid files; invalid batch behavior; limits.
- Five/six-file and aggregate-size limits; temporary-file cleanup; default hidden and
  publish/hide toggles; public route 200/404 before/after (and no 304 with an old ETag).
- Staff preview remains authorized for hidden items.
- Delete removes DATABASE rows and files/variants; direct URL 404.
- Admin individual/bulk delete uses the shared service; forced unlink failure gives
  incomplete-cleanup feedback and retains no public access.
- Permission and CSRF tests for all mutation endpoints.
- `Redaktion` gains the gallery model permissions; non-editors remain denied.
- Gallery list template renders status text and preview.

**Known risks**
- All-or-nothing batch processing of five large files can still be slow on a low-cost VPS;
  sequential processing and the aggregate limit are documented.
- Hiding image must not delete the asset; deletion must not delete a still-referenced asset.
- Browser tests for multipart forms may need generated synthetic images.
- Gallery Admin deletion/bulk actions could bypass service cleanup if not overridden; tests
  and ModelAdmin overrides are mandatory.

---

### WP-08 – Gallery ordering

**Objective:** Make the saved gallery order editable, durable and usable without relying on
drag-and-drop alone.

**Scope**
- `sort_order` migration if not already final in WP-07; ordering service validating the full
  item ID set and ownership.
- Reorder POST endpoint; list UI with drag-and-drop enhancement and "Move up"/"Move down"
  buttons; keyboard/no-JS fallback.
- Public order query uses `sort_order, id`; hidden items participate in order.
- Tests for persistence, permutation validation and permissions.

**Requirement IDs:** G04, G05, A05, S03, NF04, NF07.

**Dependencies:** WP-07.

**Deliverables**
- Reorder view/service, template controls and small JS enhancement.
- Tests for saved order after reload and invalid reorder requests.

**Acceptance criteria**
- Reordering saved in the dashboard survives reload and is the order used by the public
  gallery query.
- Move-up/down controls work with keyboard and without JavaScript; drag-and-drop is an
  additional affordance.
- A request with missing/extra/foreign IDs is rejected without partial changes.
- Only an authorized editor can reorder; CSRF is enforced.

**Required tests**
- Service permutation test and no-partial-update test.
- View permission/CSRF tests.
- GET list reflects order after POST.
- Manual keyboard and pointer reorder check; hidden item order behavior.

**Known risks**
- Drag-and-drop and keyboard controls can diverge; both must submit the same order form.
- Concurrent edits are unlikely (single editor) but the transaction must reject invalid sets.

---

### WP-09 – Announcements editor

**Objective:** Let the operator create, edit, activate/deactivate and expire announcements
without a draft workflow or scheduler.

**Scope**
- Dashboard list and form for `Announcement` (title, plain-text body, start/end dates, active).
- German date validation, automatic status labels, success/error messages, permission checks.
- Default active behavior documented and tested; no background job.
- Public display is added in WP-12; this package delivers the editor and model behavior.

**Requirement IDs:** M01, M02, M04 (manual deactivation), A03, A04, A05, A06 (auth), S03, S05,
NF01, NF07. Public display requirements M03/M05 are completed in WP-12.

**Dependencies:** WP-02, WP-03.

**Deliverables**
- Dashboard announcements list/form and template.
- Tests for date validation, active state, permission and direct publish of saved data.

**Acceptance criteria**
- The owner can enter title/text/start/end and active state; end before start is rejected with
  a German message and no change.
- Saving an active announcement stores it; disabled announcements remain stored but are not
  selected by the public query (verified in WP-12 integration).
- Form/list labels and statuses are clear in Swiss Standard German; invalid input preserves
  stored data.
- Only the editor permission can create/change; CSRF is enforced.

**Required tests**
- Date validation and inclusive boundary model cases (time-zone behavior completed in WP-12).
- Create/update/disable form posts; unauthorized and CSRF cases.
- Default active setting and status formatting.
- No scheduler/background process required.

**Known risks**
- Announcement active default is a product decision; confirm before implementation.
- The public page must not cache stale announcement state; that constraint is implemented and
  tested in WP-12.

---

### WP-10 – Public one-pager foundation, legal pages, SEO and legacy redirects

**Objective:** Render the public one-pager shell and all fixed editorial/legal content with
central contact information, responsive navigation, accessible structure and legacy URL
redirects. Gallery and announcement sections are integrated in following WPs.

**Scope**
- Public `/` view and template: header, navigation, title/hero, welcome, hier & jetzt, Wann &
  Wo, footer, contact/phone/address, site image slots, legal links.
- Legal `/impressum/` and `/datenschutz/` pages from `LegalPage`.
- Fixed section anchors and mobile navigation; skip link; semantic headings; accessible
  labels/alt; no external fonts/maps/trackers; lazy image attributes and dimensions.
- Central contact/address/phone and derived directions link; no embedded map; hours line breaks.
- SEO titles/meta descriptions, canonical links, sitemap, robots, dashboard noindex behavior;
  permanent redirects from all 8.1 URLs (with/without trailing slash).
- A07 "view public page" links in dashboard to the corresponding anchors.
- Footer/legal AGPL source offer using the deployment-configured `APP_SOURCE_URL` and license
  link; no secrets or private media exposed. Brand logo/wordmark is a deployment-supplied
  gitignored asset (not committed) with a text company-name fallback when absent.
- Apply the confirmed preliminary public palette: background `#18181B`, secondary surfaces
  `#27272A`, accent `#DF1017`, primary text `#F5F5F4`, secondary text `#B4B4B8`, borders
  `#3F3F46`. Modern elegant dark appearance, generous spacing, prominent photography,
  restrained red accents and prominent telephone CTA. The original Impuls logo is obtained
  by the PO, must not be redesigned/committed, and is supplied as a deployment asset; use
  neutral placeholders during development. The preferred variant retains red Impuls lettering
  with an off-white Coiffure wordmark on dark backgrounds. Final layout/design is subject to
  PO approval.
- Explicit legacy redirects for `/impressum` and `/impressum/` to the canonical legal page
  (do not rely solely on `APPEND_SLASH`), and for the anchor paths with/without trailing slash.
- No public gallery yet (WP-11) and no public announcements yet (WP-12); those sections must
  not render broken/empty containers during this intermediate state.

**Requirement IDs:** F01, F02, F03, F04, F05, F07, F08, F10, F11, C03, C04, C06 (public
rendering), A07, NF01, NF02, NF03, NF04, NF05, NF08, NF09, S12 (public exposure tests).

**Dependencies:** WP-01, WP-02, WP-04, WP-05, WP-06, and G2 (design approval for final visual
implementation). WP-09 is not required to build the static portion.

**Deliverables**
- Public views/templates, header/footer, navigation, legal templates and responsive styling.
- SEO/robots/sitemap and redirect URLs with tests.
- Dashboard links to public anchors.
- Responsive/manual check report for 360/768/1440.

**Acceptance criteria**
- The one-pager is usable at 360, 768 and 1440 CSS pixels without horizontal scrolling; the
  navigation reaches the fixed sections. Public-site responsiveness is fully required.
- Phone and full address are visible without scrolling on standard desktop and smartphone
  views; the phone link is valid and the CTA uses `tel:` (no booking form).
- Stored welcome/hier/title/legal text and images appear in the right sections; allowed rich
  formatting is preserved and unsafe HTML is not executed.
- Public rich-text rendering of malicious stored values (including values written through
  ORM bypasses) uses the shared render-time sanitizer.
- Opening-hours line breaks and all central contact data are consistent and updated from one
  source.
- The directions link is clearly labelled and external; no map iframe or third-party script is
  loaded before clicking. Footer reaches both legal pages.
- Legacy paths return 301 to the specified anchors/targets; sitemap/robots include the intended
  public/private paths; dashboard/admin have noindex.
- The deployed site exposes the AGPL source link for the exact release and the license; no
  brand logo or customer content is taken from the public repository.
- No analytics, tracking, external fonts or embedded maps are present.

**Required tests**
- Public view response for each section and legal page; content/escaping.
- Contact consistency after editing settings; phone href normalization.
- Hours line-break rendering.
- No third-party iframe/script/map in rendered HTML; external directions URL uses the current
  address.
- Redirect status/Location for every 8.1 path, with and without trailing slash.
- Explicit `/impressum` and `/impressum/` redirect test to the canonical legal page.
- sitemap/robots contents; noindex headers for dashboard/admin.
- AGPL source link renders from `APP_SOURCE_URL`; brand fallback works without a committed
  logo.
- Public rendering test for a stored unsafe rich-text payload that bypassed form/model
  sanitization; outbound output is cleaned and scripts/events/unsafe URLs never execute.
- Mobile navigation and keyboard/focus manual checks.
- Responsive widths manual or browser check.

**Known risks**
- Final visual design must be approved before the styling is finalized (G2); this package can
  merge structural templates with neutral tokens but not be called visually final.
- Original logo/brand assets must be supplied by the PO/deployment and not committed; no
  redesign of the original Impuls mark is permitted.
- Legacy URL list is taken from requirements; unknown old paths need Product Owner confirmation.
- External directions provider choice affects privacy wording and URL generation.
- Protected brand assets must be supplied by the deployment (not committed); absent assets
  must fall back cleanly to the company name.

---

### WP-11 – Public gallery, responsive images and lightbox

**Objective:** Integrate the published gallery into the public page with the stored order,
performance-conscious image loading and a keyboard-accessible enlarged view.

**Scope**
- Public gallery section using `GalleryItem` published query ordered by `sort_order, id`;
  gallery heading/intro from `SectionContent(impulse)`.
- `srcset`/`sizes`, `loading="lazy"`, `decoding="async"`, intrinsic width/height, responsive
  grid; first-image eager policy only if verified.
- Native `<dialog>` lightbox with large variant loaded on open, close/prev/next, Escape,
  focus return, keyboard controls; normal-image fallback link.
- Hidden/deleted item exclusion and old public URL 404 verification; no empty gallery container.
- Synthetic 50-image performance/responsive check.

**Requirement IDs:** F06, G06, G10, NF03, NF04, S08, S12, NF07.

**Dependencies:** WP-07, WP-08, WP-10.

**Deliverables**
- Public gallery template/partial, responsive image markup, lightbox JS and tests.
- 50-image synthetic test case and manual mobile check notes.
- Update to public query/tests for ordering and publication.

**Acceptance criteria**
- Published images appear in the stored order; hidden images are absent; no empty section
  wrapper remains when there are no published images.
- Images provide responsive candidates and intrinsic dimensions; non-viewport images are lazy;
  opening the lightbox does not load all large variants and does not shift the page layout.
- The enlarged view is keyboard-operable, closes with Escape/close button, returns focus, and
  has an accessible name/alternative.
- Hidden/deleted images are not reachable anonymously through old URLs; staff preview remains
  available.
- A 50-image gallery remains usable on a mobile viewport with no horizontal overflow.

**Required tests**
- Public gallery ordering/published filtering; hidden exclusion.
- Render assertions for srcset/lazy/dimensions and absence of broken/empty container.
- Dialog behavior manually in browser; JS can be covered by browser/manual checklist.
- Public URL 200/404 after visibility change; deletion.
- 50-image synthetic rendering/performance smoke.

**Known risks**
- Application-served images with no-cache may add request load; verify at target scale and
  consider proxy handoff only with measurements.
- Browser differences in `<dialog>` and Quill behavior require manual checks.
- Without a design final, grid/aspect choices may change after G2.

---

### WP-12 – Public announcements display

**Objective:** Show only active announcements within their inclusive date range, with no empty
container and no background job.

**Scope**
- Public query/service for active announcements in `Europe/Zurich`, inclusive start/end.
- Template rendering title/plain text with line breaks; omit section if none.
- Time-zone boundary tests (start day, end day, inactive, future, expired).
- Ensure no page cache/background scheduler is required; document the request-time rule.

**Requirement IDs:** F09, M03, M04, M05, S05, NF07.

**Dependencies:** WP-09, WP-10.

**Deliverables**
- Announcement query/service and public section template.
- Tests for all date/active combinations and empty output.

**Acceptance criteria**
- A future announcement is invisible before start; visible on start and through end; invisible
  after end, without re-saving or deployment.
- Inactive announcements are never visible regardless of dates.
- No public section/container is rendered when no announcement is valid.
- Announcement title/text are escaped and line breaks preserved; time zone is explicitly
  `Europe/Zurich`.

**Required tests**
- Boundary cases for `start_date == today`, `end_date == today`, before/after, inactive.
- DST/time-zone regression tests with frozen or injected `today`.
- Public HTML contains no announcement wrapper for empty results.
- Editing/active state changes are reflected on next request without background jobs.

**Known risks**
- Caching in a future hosting layer could extend expired visibility; deployment docs prohibit
  long-lived page caching unless invalidation is implemented.
- Announcement body is plain text; if rich text is later wanted, a separate sanitizer scope is
  required.

---

### WP-13 – Security hardening, production configuration, deployment and manual backup documentation

**Objective:** Close the security/deployment checklist without committing to a hosting provider,
and document and verify manual database backup/restoration.

**Scope**
- Production settings (final hardening of the WP-01 fail-closed baseline): `DEBUG=False`,
  required `SECRET_KEY`/`ALLOWED_HOSTS`,
  secure cookie and
  CSRF settings, trusted proxy handling, security headers, logging configuration without
  secrets, environment variable documentation and an explicit startup validation that fails
  if required secrets/settings are missing; `python manage.py check --deploy`.
- Deployment documentation: WSGI process, persistent SQLite and private media paths, static
  collection, migrations (including django-axes), superuser/editor creation, reverse proxy
  boundaries, no public media mapping, TLS/HTTPS, release and rollback steps, no automated
  deployment, Axes reset commands, protected brand-asset provisioning and AGPL source link.
  Document a reverse-proxy request-body limit appropriate for the 5-file/40 MiB upload
  policy, and strict separation between `PRIVATE_MEDIA_ROOT` and publicly served
  `STATIC_ROOT`/static paths. Include the manual orphan-cleanup command and recovery
  procedure for incomplete physical deletion.
- Manual backup/restore runbook: SQLite online backup and restore in a separate test
  environment, integrity check, media paths, missing media fallback, backup location/ownership,
  retention recommendations; record the test drill. No backup code, scheduler or service.
- CI additions: deploy-check job, secret scan/ignore verification and dependency audit policy.
- License/version evidence: record the approved lockfile tree (Django 5.2.20, Pillow 13.0.0,
  nh3 0.3.8, django-axes 9.1.1, asgiref 3.14.0, sqlparse 0.6.1) and licenses; record
  Quill 2.0.3/Tailwind 4.3.5 npm versions and notices; document `APP_SOURCE_URL` and the
  protected-assets boundary. Reassess Quill CVE-2025-15056 and Pillow advisories before
  production; do not change approved versions without PO approval.
- Documentation of accepted warnings (if any), with Product Owner decision.

**Requirement IDs:** S01–S12 (closure and verification), S11, NF10, NF11, NF12, 12, 10.3
(production/dev docs), NF06, NF09 (deployment redirect verification).

**Dependencies:** WP-10, WP-11, WP-12 (the full public surface must exist to check it).

**Deliverables**
- Production settings and environment documentation.
- `docs/DEPLOYMENT.md` and `docs/BACKUP.md` (or README sections) with concrete commands and
  prerequisites; no provider-specific commitment.
- `THIRD_PARTY_NOTICES`/license inventory and source-offer/asset-boundary documentation.
- Backup/restore test record in a separate test environment.
- CI deploy-check and audit jobs; security configuration tests.

**Acceptance criteria**
- `python manage.py check --deploy` runs with production-like variables; all warnings are fixed
  or documented as consciously accepted risks with a rationale.
- Production configuration rejects missing secrets, DEBUG true, insecure cookies, missing
  allowed hosts, missing private media/database paths, missing `APP_SOURCE_URL` or disabled
  Axes and fails at startup rather than using insecure fallbacks; HTTPS/proxy settings are
  explicitly documented.
- Deployment instructions cover migrate (including Axes), no cache-table step, collectstatic,
  WSGI restart, static serving, brand-asset provisioning, private media non-exposure, Axes
  reset and manual release approval.
- The AGPL source link is present for the deployed release; Quill/dependency licenses and
  protected asset exclusions are documented.
- Production hardening records the external Python/npm dependency security review and the
  Quill/Pillow advisory reassessment; it does not treat the offline `--no-audit` flag as an
  audit.
- The backup runbook can be followed to create a consistent SQLite backup and restore it into
  a test environment; media path dependencies and re-upload fallback are documented.
- No automated backup/deploy/hosting feature is added.

**Required tests**
- Settings tests for production safety flags and required environment values.
- Tests that production settings raise an explicit error for each missing/invalid required
  secret or insecure setting, with no insecure fallback.
- Security header/cookie assertions in a production-config test client.
- `check --deploy` CI command.
- Existing security suite re-run; secret/ignore checks.
- Axes migrations/configuration and documented reset command verified in the test environment.
- Quill/Pillow security advisory assessment and external dependency audit evidence recorded.
- Manual backup/restore drill report; commands run and results recorded.
- Confirm `STATIC_ROOT` and `PRIVATE_MEDIA_ROOT` are distinct and private media is not mapped.
- License/version inventory matches the offline wheelhouse/npm lock metadata; `APP_SOURCE_URL`
  and brand-asset fallback are verified.

**Known risks**
- Actual hosting may impose different proxy, filesystem or logging constraints; docs must be
  revisited when hosting is chosen.
- Manual restore has human error risk; the separate-environment drill and checklist mitigate it.
- Any remaining deploy-check warning needs explicit Product Owner acceptance, not silent suppression.

---

### WP-14 – Integration acceptance, QA and requirement verification

**Objective:** Verify the complete system against the agreed acceptance scenarios, security
matrix and non-functional checks, and leave a clear release-readiness report.

**Scope**
- End-to-end tests for the scenarios in `REQUIREMENTS.md` 14.1: phone-first contact, text
  change, hours, central images, gallery upload/order/hide/delete, holiday announcement,
  permissions, upload/text security, legacy URLs, manual restore reference and operator task
  usability.
- Full permission/policy matrix, CSRF, direct URL and hidden media regression suite.
- Re-run the review-specific regression suites: Quill/XSS storage-bypass rendering,
  django-axes on dashboard and Admin login (cooldown/reset/proxy), five-file/40 MiB upload
  limits, conditional-304-after-hide/deletion, orphan cleanup, production startup validation
  and license/source-link checks.
- Manual responsive/accessibility checks at 360/768/1440; keyboard lightbox/editor; 50-image
  gallery; browser checks; final content placeholder review.
- Separate operator usability acceptance: the operator (or PO with the operator) performs
  text change, image management, announcement and login/logout tasks; results are recorded
  separately from technical QA. A08 remains SHOULD and is not a release blocker.
- Performance qualitative review and any approved target; no formal accessibility audit.
- Final requirement traceability and known limitations; report SHOULD items not implemented.
- No feature additions unless a Product Owner-approved correction is needed.

**Requirement IDs:** NF01, NF02, NF04, NF07, A08 (SHOULD), S12, 14.1, 14.2, 10.3, NF08
(verification).

**Dependencies:** WP-01 through WP-13.

**Deliverables**
- Integration test additions and a QA/acceptance checklist with actual results.
- Requirement traceability matrix with pass/not-applicable/known-limitation entries.
- Manual checks record for responsive, keyboard, focus, contrast, gallery and operator tasks.
- Separate operator usability acceptance record (scenarios, environment, date, results and
  follow-ups).
- Release-readiness summary for the Product Owner (no production deployment).

**Acceptance criteria**
- All MUST requirements in `REQUIREMENTS.md` have a mapped implementation and passing test or
  documented manual acceptance. SHOULD items are either implemented or explicitly reported as
  not implemented.
- The 14.1 scenarios pass in a test environment using synthetic data.
- Review-specific security tests (Quill/nh3, Axes, private media conditional responses,
  upload limits/cleanup, Admin bulk deletion, Quill client-side XSS) pass; Quill browser
  compatibility checks are recorded.
- Public site responsiveness at 360/768/1440 passes; dashboard has no broken layout at those
  widths, but specialized smartphone editor/upload optimization is not required (A08 SHOULD).
- Operator usability acceptance is documented separately and includes the required editing,
  image management and announcement tasks.
- No test is disabled or weakened to obtain a green result; known failures are reported.
- No secrets, production data, customer photos, protected brand assets, database files or
  backups are in the repo.
- Product Owner can review the report and decide whether implementation can start/continue.

**Required tests**
- Full `python manage.py test` suite, deploy check, CSS/Quill asset freshness and external
  dependency security audit evidence (offline `--no-audit` is not an audit).
- New integration tests for 14.1 and all S12 security cases.
- New review-specific tests for Quill storage bypasses, Axes login surfaces, conditional 304
  prevention, batch/aggregate limits, orphan cleanup, Admin bulk deletion, Quill client-side
  XSS and production fail-fast validation.
- Manual responsive/keyboard/browser checklist; 50-image gallery.
- Operator task acceptance with separate recorded results.
- Manual backup/restore reference check (or reference to WP-13 drill).

**Known risks**
- Final design and legal content may change after tests; the report must state the tested
  content/design version.
- No numeric performance gate until hosting is chosen; only qualitative checks can be signed
  off here.
- JS behavior still relies on manual browser tests; no heavy browser framework is introduced.

---

## 2. Requirement traceability

All MUST requirement IDs are mapped below. SHOULD IDs are included where implemented; items
that remain unimplemented must be reported in WP-14.

### 2.1 Functional requirements

| ID | Priority | Work packages |
|---|---|---|
| F01 | MUST | WP-10 |
| F02 | MUST | WP-10 |
| F03 | MUST | WP-10 |
| F04 | MUST | WP-10 |
| F05 | MUST | WP-10 |
| F06 | MUST | WP-11 |
| F07 | MUST | WP-10 |
| F08 | MUST | WP-10 |
| F09 | MUST | WP-12 |
| F10 | MUST | WP-10 |
| F11 | SHOULD | WP-10 |

### 2.2 Dashboard and authentication

| ID | Priority | Work packages |
|---|---|---|
| A01 | MUST | WP-03 |
| A02 | MUST | WP-03 |
| A03 | MUST | WP-03, WP-05 |
| A04 | MUST | WP-05, WP-06, WP-07, WP-09 |
| A05 | MUST | WP-03, WP-05, WP-06, WP-07, WP-09 |
| A06 | MUST | WP-03 |
| A07 | SHOULD | WP-10 |
| A08 | SHOULD | WP-05, WP-06, WP-07 |
| A09 | MUST | WP-02, WP-03 |

### 2.3 Editorial content and gallery

| ID | Priority | Work packages |
|---|---|---|
| C01 | MUST | WP-02, WP-05, WP-10 |
| C02 | MUST | WP-02, WP-05 |
| C03 | MUST | WP-02, WP-05, WP-10 |
| C04 | MUST | WP-02, WP-05, WP-10 |
| C05 | MUST | WP-04, WP-06 |
| C06 | MUST | WP-02, WP-05, WP-10 |
| G01 | MUST | WP-04, WP-07 |
| G02 | SHOULD | WP-07 |
| G03 | MUST | WP-07 |
| G04 | MUST | WP-08 |
| G05 | SHOULD | WP-08 |
| G06 | MUST | WP-04, WP-07, WP-11 |
| G07 | MUST | WP-07 |
| G08 | MUST | WP-04, WP-06, WP-07 |
| G09 | MUST | WP-04 |
| G10 | MUST | WP-11 |
| G11 | MUST | WP-04, WP-07 |

### 2.4 Announcements

| ID | Priority | Work packages |
|---|---|---|
| M01 | MUST | WP-02, WP-09 |
| M02 | MUST | WP-02, WP-09 |
| M03 | MUST | WP-02, WP-12 |
| M04 | MUST | WP-09, WP-12 |
| M05 | MUST | WP-12 |

### 2.5 Non-functional requirements

| ID | Priority | Work packages |
|---|---|---|
| NF01 | MUST | WP-05, WP-06, WP-07, WP-10, WP-14 |
| NF02 | MUST | WP-10, WP-14 |
| NF03 | MUST | WP-01, WP-04, WP-10, WP-11 |
| NF04 | MUST | WP-05, WP-10, WP-11, WP-14 |
| NF05 | MUST | WP-01, WP-10 |
| NF06 | MUST | WP-01, WP-02, WP-13 |
| NF07 | MUST | WP-01 and every functional work package; WP-14 |
| NF08 | SHOULD | WP-10 |
| NF09 | MUST | WP-10 |
| NF10 | MUST | WP-01, WP-13 |
| NF11 | MUST | WP-01, WP-13 |
| NF12 | MUST | WP-13 |

### 2.6 Security requirements

| ID | Priority | Work packages |
|---|---|---|
| S01 | MUST | WP-01, WP-13 |
| S02 | MUST | WP-01, WP-13 |
| S03 | MUST | WP-03, WP-05, WP-06, WP-07, WP-08, WP-09 |
| S04 | MUST | WP-01, WP-13 |
| S05 | MUST | WP-02, WP-05, WP-09, WP-12 |
| S06 | MUST | WP-01, WP-03 |
| S07 | MUST | WP-04, WP-06, WP-07 |
| S08 | MUST | WP-04, WP-06, WP-07, WP-11 |
| S09 | MUST | WP-05, WP-13 |
| S10 | MUST | WP-01, WP-13 |
| S11 | MUST | WP-01 (CI foundation), WP-13 |
| S12 | MUST | WP-03, WP-04, WP-05, WP-07, WP-11, WP-14 |

### 2.7 Other requirement sections

| Requirement | Work packages |
|---|---|
| 8.1 legacy URLs / NF09 | WP-10 |
| 10.3 development environment | WP-01, WP-13, WP-14 |
| 12 manual backup/restoration / NF12 | WP-13, verified in WP-14 |
| 14.1/14.2 acceptance and DoD | WP-14 |
| AGPL source offer / protected assets | WP-10, WP-13, verified in WP-14 |

---

## 3. Requirements needing clarification before or during implementation

These are questions, not assumptions hidden in code. The architecture proposal records the
corresponding defaults; the Product Owner should confirm or change them.

1. **Quill surface (WP-02/WP-05):** Quill is confirmed. Confirm the restricted toolbar (bold,
   italic, ordered/unordered lists, links) and browser compatibility expectations; anything
   beyond that is out of scope.
2. **Upload operation (WP-04/WP-07):** The JPEG/PNG/WebP, 15 MiB per file, 8,000 px/40 MP,
   five-file batch, 40 MiB aggregate, WebP variant and no-HEIC limits are confirmed. Confirm
   whether the owner can export HEIC to JPEG when needed and whether non-decorative images
   require alt text at save time.
3. **Gallery default (WP-07):** Confirm new gallery uploads start hidden and publishing is
   explicit. Is a "publish selected" bulk action needed, or per-item only?
4. **Site images (WP-06):** Confirm that saving a replacement title/salon/portrait image is
   explicit publication (no separate publish checkbox). C05/A04 imply this; G11 mentions
   explicit image approval generally.
5. **Announcements (WP-09/WP-12):** Confirm plain text, both dates required, inclusive dates in
   Europe/Zurich, active default true, order by start date. Is an open-ended (no end date)
   announcement needed? If so, update requirements/model before WP-02.
6. **Directions link (WP-10):** Confirm the external provider or whether the address alone
   should be shown with a generic maps link. The proposal derives the link from central address
   fields and loads nothing before click.
7. **Design/branding (G2):** Preliminary palette and dark public/light dashboard direction are
   confirmed. Final layout approval, original Impuls logo files, typography and any
   self-hosted font licence are still required; the original logo must not be redesigned or
   committed.
8. **Dependency security review (WP-05/WP-13):** Assess Quill 2.0.3 CVE-2025-15056 against
   the integration, add client-side XSS tests and reassess known Pillow 13.0.0 advisories
   before production. Any version change requires Product Owner approval.
9. **Hosting and privacy (WP-13/G6):** Hosting, persistent volume, TLS/proxy, log retention,
   media backup location and final privacy wording are not decided. The architecture is
   provider-neutral; these items are required before production.
10. **Legacy URLs (WP-10):** Confirm that the table in 8.1 is complete and that the new privacy
    URL is `/datenschutz/`. `/impressum` and `/impressum/` are both explicit redirects to the
    canonical legal page, not APPEND_SLASH-only.
11. **Roles (WP-03):** Confirm one editor group/account initially and separate technical-admin
    accounts; confirm admin-only password resets.
12. **URLs and session policy (WP-03/WP-10):** Confirm `/dashboard/`, `/anmelden/`, `/impressum/`
    and `/datenschutz/` are acceptable paths, and whether the proposed 12-character password
    minimum/session duration is suitable.
13. **Content placeholders (G5):** Confirm whether unapproved placeholder text may appear in a
    first non-public deployment. No placeholder implies approval for live publication.
14. **A08 priority:** Confirmed as SHOULD by the Product Owner; it remains a UX quality target
    and is not reclassified as MUST.

---

## 4. PR and review process

- Each work package is implemented on a branch from the current approved `main` and submitted
  as one PR. The PR links to this roadmap, lists requirement IDs, scope, decisions, tests and
  actual test results, and states limitations.
- Tests and system checks must pass before review. Test results are reported as actually
  executed; tests that cannot run because of the environment or unapproved tooling are
  reported, not hidden.
- The Product Owner reviews and merges. Clawron never merges, deploys or changes repository
  permissions. Commits, PR titles and descriptions are in English.
- No production credentials, production database, customer photos, real personal data or
  backups are used or committed. Test data is synthetic.
- Merging a PR confirms that work package only and does **not** authorize starting the next
  work package. After a PR is merged, update the roadmap/README only for the completed package
  and await explicit Product Owner authorization for the next package. If a requirement or
  scope problem appears, stop and report it instead of silently expanding scope.
- Work package completion also requires documentation and migrations to be updated, no
  unreviewed features, and no secrets committed (`REQUIREMENTS.md` 14.2).

## 5. First action after approval

Once this roadmap and `ARCHITECTURE.md` are approved, the first implementation step is WP-01;
the verified sandbox/infrastructure gate G4 is complete, but WP-01 must still perform its
project-specific installation and verification. No application code or dependency installation
should begin before that approval.
