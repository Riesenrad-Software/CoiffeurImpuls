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

## Baseline login protection

`django-axes` is enabled in all settings with the approved baseline:
five failed attempts, one-hour cooldown, reset on success, lockout key
`[["username", "ip_address"]]`, and successful-login audit logging disabled.
The Django Admin login at `/admin/login/` is protected by Axes; the WP-02
content models are registered behind this protection. The approved dependency
tree does not include `django-ipware`, so Axes uses `REMOTE_ADDR` and does not
trust forwarded headers. WP-03 completes the custom dashboard login
integration, lockout template and full tests.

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
rows in the Admin; announcements support full create/update/delete. The
`get_solo()`/`get_for_key()` lookups are read-only and raise `DoesNotExist` if
a seeded row is missing; fixed rows reject deletion and key changes at the
model layer.

Rich text uses the shared `nh3` allowlist in `content/sanitizers.py`
(`p`, `br`, `strong`, `em`, `ul`, `ol`, `li`, `a` with `href`/`title` only and
`http`/`https`/`mailto`/`tel` plus relative links). Admin forms and
`SanitizedHTMLField` normalize on write; the render-time sanitizer is added in
WP-05. `content.services` provides phone normalization/`tel:` links and
address/directions helpers used by later public views. Empty contact input is
treated as "not configured"; invalid non-empty phone numbers or directions
templates raise `ValueError`. `DIRECTIONS_URL_TEMPLATE` in settings is the single
definition of the external directions URL template.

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
production fail-closed validation, baseline Axes protection for the Django
Admin login, and the WP-02 content models, constraints, sanitizer, contact
helpers and Admin permissions/forms.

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

The `Redaktion` group is the only editorial group. It will receive view/add/
change/delete permissions for the editorial models from `content`,
`media_assets` and `gallery`; it receives no `auth` user-management
permissions and its users have `is_staff=False`. No users or groups are
created in WP-01. Group creation and permission assignment land in WP-03
(they depend on auth models and the content models from WP-02).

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
