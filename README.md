# CoiffeurImpuls

Website and editorial dashboard for Coiffeur Impuls.

This repository is at the **WP-02 – Core content models and standard Django
Admin** stage: the WP-01 runnable Django skeleton now includes the fixed
editorial content models, seeded singleton/section/legal rows, the shared
rich-text sanitizer and Django Admin registrations. Dashboard views, public
rendering and image handling belong to later work packages.

## Approved toolchain

| Tool | Version |
|---|---|
| Python | 3.13.5 |
| Django | 5.2.20 |
| Pillow | 13.0.0 |
| nh3 | 0.3.8 |
| django-axes | 9.1.1 |
| asgiref | 3.14.0 |
| sqlparse | 0.6.1 |
| Node.js LTS (build/CI only) | 24.24.0 |
| npm | 11.21.3 |
| Tailwind CSS / `@tailwindcss/cli` | 4.3.5 |
| Quill | 2.0.3 |

No dependency may be added or upgraded without Product Owner approval and
security review.

## Local development installation

This is the general setup for developers outside the provisioned Clawron sandbox.
It requires network access to PyPI and the npm registry.

Install Python 3.13.5, Node.js 24.24.0 LTS and npm 11.21.3, then run:

```sh
python3.13 -m venv .venv
source .venv/bin/activate

# Install the exact pinned Python versions from PyPI, verifying all hashes.
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt

# Install the exact frontend versions from package-lock.json and verify
# package integrity against the committed lockfile.
npm ci --ignore-scripts --no-audit --no-fund \
  --allow-git=none --allow-remote=all

cp .env.example .env
# Replace the placeholder DJANGO_SECRET_KEY in .env before running.
```

The Python requirements pin exact versions and include SHA-256 hashes;
`--require-hashes` makes pip enforce them. `npm ci` installs the exact
`package.json`/`package-lock.json` versions and verifies the lockfile integrity.

Build the committed frontend assets, apply the database migrations (including
the django-axes tables) and start the development server:

```sh
npm run build:css
npm run build:vendor
python manage.py migrate
python manage.py ensure_redaktion_group
python manage.py runserver
```

The committed `static/css/app.css` and `static/vendor/quill/` assets are
already present; rebuild them after changing Tailwind source, templates,
styles or vendor-copy inputs.

## Clawron sandbox installation

The Clawron development sandbox has no network access. The read-only
`/wheelhouse` Python wheelhouse, the `/opt/clawron/npm-cache` npm cache and the
`/opt/clawron/npm-catalog` package catalogue are provisioned specifically for
that sandbox environment and are not part of a normal developer workstation.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install --no-index --find-links=/wheelhouse --require-hashes -r requirements.txt

rm -rf .npm-cache
cp -a /opt/clawron/npm-cache .npm-cache
export npm_config_cache="$PWD/.npm-cache"
npm ci --offline --ignore-scripts --no-audit --no-fund \
  --allow-git=none --allow-remote=all

cp .env.example .env
npm run build:css
npm run build:vendor
python manage.py migrate
python manage.py ensure_redaktion_group
python manage.py runserver
```

Remove the temporary `.npm-cache` directory when finished; it is ignored by
Git. `node_modules` and `.venv` are also ignored and must never be committed.

For an approved dependency change in the sandbox (requires Product Owner
approval), use the same offline install with exact pins:

```sh
npm install --offline --save-exact --ignore-scripts --no-audit --no-fund \
  --allow-git=none --allow-remote=all <approved-package>@<approved-version>
```

## Environment configuration

`.env.example` contains placeholders only. Copy it to `.env` for local
development; `.env` is ignored by Git. Settings read values from the process
environment; `config.settings.dev` also loads a local `.env` file without
overriding already-set variables.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Debug flag; production requires `false` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated explicit hosts |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Optional comma-separated HTTPS origins |
| `DJANGO_DATABASE_PATH` | SQLite file path; production requires an absolute path |
| `DJANGO_PRIVATE_MEDIA_ROOT` | Private media directory outside the repository; production requires an absolute existing writable directory |
| `DJANGO_STATIC_ROOT` | Static collection directory; production path must be writable or have a writable parent |
| `DJANGO_APP_SOURCE_URL` | HTTPS URL for the AGPL corresponding-source link; required in production |
| `DJANGO_SESSION_COOKIE_SECURE` | Production requires `true` |
| `DJANGO_CSRF_COOKIE_SECURE` | Production requires `true` |
| `DJANGO_AXES_ENABLED` | Production requires `true` |
| `DJANGO_TRUST_X_FORWARDED_PROTO` | Set `true` only behind a trusted TLS proxy |

`config.settings.prod` validates these values while importing and raises
`ImproperlyConfigured` instead of falling back to insecure defaults. Missing or
placeholder-like secrets, `DEBUG` other than false, empty/wildcard hosts,
relative or missing paths, a private media root inside the repository or
`STATIC_ROOT`, non-HTTPS source URLs, insecure cookie flags and disabled Axes
are rejected. WP-13 performs final production hardening.

Settings modules:

- `config.settings.dev` – local development defaults and `.env` loading.
- `config.settings.test` – in-memory test database, temporary private media
  root outside the repository and fast test password hashing.
- `config.settings.prod` – fail-closed production configuration.

## Authentication, roles and dashboard shell

The editor dashboard is protected by Django Auth and `django-axes`:

- `GET /anmelden/` shows the German login form (a small `LoginView` subclass);
  a successful login redirects to `/dashboard/` or a safe `next` target.
- `POST /abmelden/` logs out and flushes the session; a later dashboard request
  redirects to `/anmelden/` again. Logout is POST-only and CSRF-protected.
- Sessions use Django's database session backend, `HttpOnly` cookies,
  `SameSite=Lax`, an eight-hour session age, and secure cookies in production.
- Login, logout and all dashboard responses carry
  `X-Robots-Tag: noindex, nofollow`; the templates also render a
  `meta robots` noindex tag. Dashboard responses send `Cache-Control: no-store`.

`/dashboard/` is the protected shell with German navigation labels, a login
header, POST logout form, message rendering, an orientation page and protected
placeholder routes for the later editorial sections. Every dashboard view uses
`dashboard.permissions.EditorRequiredMixin` (or the `editor_required`
decorator for function views), which requires login plus the
`content.change_sectioncontent` permission. Anonymous requests redirect to
`/anmelden/`; authenticated users without the editorial permission receive 403.
The dashboard contains no links to `/admin/`.

### Login protection with django-axes

Axes protects both `/anmelden/` and `/admin/login/` with the approved settings:
five failed attempts, a one-hour cooldown, reset on success and the combined
lockout key `[["username", "ip_address"]]` (validated against the pinned
django-axes 9.1.1 release in tests). A locked request returns status 429 with
the generic German message "Zu viele fehlgeschlagene Anmeldeversuche. Bitte
versuchen Sie es später erneut." from `templates/accounts/locked_out.html`;
known and unknown usernames produce the same response and no remaining time is
shown. A lockout on one login URL applies to the other for the same username
and client IP.

Axes uses its database handler and its own migrations; `migrate` applies them
and no cache table, Redis, custom throttle or external WAF is required.
`AXES_DISABLE_ACCESS_LOG=True` and `AXES_ENABLE_ACCESS_FAILURE_LOG=False`, so
successful-login audit logging and access-failure logging are disabled.
`AccessAttempt` rows are removed by Axes' cooldown cleanup on subsequent
authentication activity or cleared manually. They contain the attempted
username, client IP, user agent, request path and timestamps, plus
Axes-masked request data (password values are masked). The privacy statement
(WP-10) must describe these login-attempt records. No background cleanup task
is configured.

Server-side recovery commands (technical administrators only):

```sh
python manage.py axes_list_attempts
python manage.py axes_reset
python manage.py axes_reset_username <username>
python manage.py axes_reset_ip <ip-address>
python manage.py axes_reset_ip_username <ip-address> <username>
```

Cooldown expiry restores access automatically. Axes log-reset commands exist
but are unnecessary while access logging is disabled.

The approved dependency tree does not include the optional `django-ipware`
package. Axes therefore uses the `REMOTE_ADDR` fallback; the settings
explicitly pin `AXES_IPWARE_META_PRECEDENCE_ORDER = ("REMOTE_ADDR",)` and
`X-Forwarded-For`/`X-Real-IP` headers are not trusted. Behind a reverse proxy
all requests may share the proxy address, so the combined username+IP key
effectively becomes per-username. This is an accepted limitation: it still
limits repeated attempts against an account but does not provide distributed
attack protection. Adding `django-ipware` or a client-IP callable requires
Product Owner approval.

### Redaktion group and account setup

Run `python manage.py ensure_redaktion_group` after `migrate`. The idempotent
command creates or updates the `Redaktion` group with view/add/change/delete
permissions for the editorial content models (and no `auth` user-management
permissions). It creates no users and no passwords. Later work packages extend
the explicit permission list when they add editorial models.

Create the technical administrator with `python manage.py createsuperuser` in
a controlled environment, or ask an existing technical administrator to do it
in `/admin/`. In `/admin/`, create the operator account and set
`is_staff=False` and `is_superuser=False`, then add the account to the
`Redaktion` group. Technical administrators use separate staff/superuser
accounts and can reset passwords in `/admin/`; there is no self-service
registration, password-reset email path or default user/password.

## Content models and Django Admin

`content` defines the fixed editorial content used by later work packages:

- `SiteSettings` – singleton row (`pk=1`) with company name, address and phone.
- `SectionContent` – one row per fixed section key (`title`, `welcome`,
  `hier_jetzt`, `impulse`, `wann_wo`) with heading, sanitized rich text and
  multiline opening hours.
- `LegalPage` – one row per fixed legal key (`impressum`, `datenschutz`).
- `Announcement` – title, plain-text body, inclusive start/end dates, active
  flag and a database constraint enforcing `end_date >= start_date`.

A data migration creates the singleton, section and legal rows with empty
values; it creates no users or default passwords. Technical administrators
edit the rows in `/admin/`. Add/delete is disabled for the singleton and fixed
rows in the Admin; announcements support full create/update/delete. The seeded
rows are protected against accidental deletion and key changes.

Rich text uses the shared `nh3` allowlist in `content/sanitizers.py`
(`p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a` with `href`/`title` only and
`http`/`https`/`mailto`/`tel` plus relative links). Admin forms and
`SanitizedHTMLField` normalize on write; the render-time sanitizer is added in
WP-05. `content.services` provides phone normalization/`tel:` links and
address/directions helpers used by later public views.

## Tests and checks

The Makefile provides the baseline test target:

```sh
make test
```

This runs `python manage.py test --settings=config.settings.test`. Run the
system check separately:

```sh
python manage.py check --settings=config.settings.test
```

The suite covers the base template smoke test, test-settings isolation,
production fail-closed validation, the WP-02 content models/constraints/
sanitizer/contact helpers/Admin forms, and the WP-03 login, logout, session,
CSRF, editor/non-editor/technical-admin permission matrix, dashboard shell,
dashboard noindex headers, Redaktion group setup, Admin separation and
django-axes behavior (lockout on both login surfaces, shared username+IP key,
cooldown expiry, reset on success, reset commands, generic messages,
no-enumeration, retention settings and client-IP handling).

Production deploy check with dummy values:

```sh
TMPROOT=$(mktemp -d /tmp/coiffeurimpuls-deploy-XXXXXX)
trap 'rm -rf "$TMPROOT"' EXIT
mkdir -p "$TMPROOT/private_media"
DJANGO_SETTINGS_MODULE=config.settings.prod \
DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')" \
DJANGO_DEBUG=false \
DJANGO_ALLOWED_HOSTS=example.com \
DJANGO_DATABASE_PATH="$TMPROOT/db.sqlite3" \
DJANGO_PRIVATE_MEDIA_ROOT="$TMPROOT/private_media" \
DJANGO_STATIC_ROOT="$TMPROOT/staticfiles" \
DJANGO_APP_SOURCE_URL=https://example.com/source \
DJANGO_SESSION_COOKIE_SECURE=true \
DJANGO_CSRF_COOKIE_SECURE=true \
DJANGO_AXES_ENABLED=true \
python manage.py check --deploy
```

The temporary directory is removed when the command exits. The only current
warning is `security.W004` (`SECURE_HSTS_SECONDS`). HSTS is intentionally
deferred to WP-13 until HTTPS is confirmed for the deployment host; this
warning is recorded for that hardening work package.

## Editorial permission plan

The `Redaktion` group is the only editorial group. It currently receives
view/add/change/delete permissions for the `content` models through
`ensure_redaktion_group`; WP-04 and WP-07 extend the explicit permission list
for `media_assets` and `gallery` models. It receives no `auth`
user-management permissions, and operator accounts have `is_staff=False`.

## Frontend assets

Tailwind source is `assets/css/input.css`; scanning is explicit for
`templates/`, `dashboard/templates/` and `static/js/`. The generated CSS is
committed at `static/css/app.css` so production needs no Node.js.

```sh
npm run build:css
npm run build:vendor
```

`npm run build:vendor` copies the pinned Quill 2.0.3 JavaScript, Snow CSS,
license and bundled-license notice into `static/vendor/quill/`. No CDN
reference is used. CI rebuilds both asset sets and fails if the committed files
differ.

## CI provisioning

`.github/workflows/ci.yml` uses the approved online installation policy on
Ubuntu 24.04 with the pinned toolchain (Python 3.13.5, Node.js 24.24.0 LTS,
npm 11.21.3). CI installs Python dependencies from PyPI with
`pip install --require-hashes --only-binary=:all: -r requirements.txt`, so the
exact versions and hashes in `requirements.txt` are enforced. Frontend
dependencies are installed with `npm ci` from the committed
`package-lock.json`, preserving exact versions and lockfile integrity. CI then
rebuilds the Tailwind/Quill assets, fails on committed-asset drift, runs the
Django checks and tests, and runs `check --deploy` with production-like dummy
values. The workflow requires network access to PyPI and the npm registry.

## Dependency security audit

No dependency security audit has been run in this environment, and no approved
audit tool (`pip-audit`, `npm audit`, ...) is configured. This is not silently
skipped: it remains a required external review step before merge, and the CI
workflow emits an explicit warning recording that the audit was not run.
`--no-audit` during dependency installation does not replace this review.

## Repository hygiene

`.gitignore` excludes `.env`, local SQLite databases, private media, backups,
local logs, `static/brand`, `node_modules`, temporary `.npm-cache` copies,
virtualenvs and `staticfiles`. No secrets, customer photos, production dumps or
generated artifacts outside the intended committed CSS and Quill assets belong
in the repository.

Dependency names, exact versions and license identifiers are recorded in
`THIRD_PARTY_NOTICES.md`. Quill's license text is committed alongside its local
assets in `static/vendor/quill/LICENSE`.
