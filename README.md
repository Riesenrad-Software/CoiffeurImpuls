# CoiffeurImpuls

Website and editorial dashboard for Coiffeur Impuls.

This repository is at the **WP-01 – Repository, development baseline and CI**
stage: a runnable Django skeleton with pinned tooling, split settings, a local
Tailwind/Quill asset build, baseline login protection and smoke tests. Public
sections, content models, dashboard views and image handling belong to later
work packages.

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

## Offline installation

The development sandbox has no network access. Python wheels are read-only in
`/wheelhouse`; the approved npm cache is `/opt/clawron/npm-cache` and the
package catalogue is `/opt/clawron/npm-catalog`.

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
python manage.py migrate
python manage.py runserver
```

Remove `.npm-cache` when finished; it is ignored by Git. `node_modules` and
`.venv` are also ignored and must never be committed.

For an approved dependency change (requires Product Owner approval), use the
same offline install with exact pins:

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
The Django Admin login at `/admin/login/` is protected by Axes before WP-02
registers any content models. The approved dependency tree does not include
`django-ipware`, so Axes uses `REMOTE_ADDR` and does not trust forwarded
headers. WP-03 completes the custom dashboard login integration, lockout
template and full tests.

## Tests and checks

```sh
python manage.py check --settings=config.settings.test
python manage.py test --settings=config.settings.test
```

The baseline suite covers the base template smoke test, test-settings
isolation, production fail-closed validation and baseline Axes protection for
the Django Admin login.

Production deploy check with dummy values:

```sh
TMPROOT=$(mktemp -d /tmp/coiffeurimpuls-deploy-XXXXXX)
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

The only current warning is `security.W004` (`SECURE_HSTS_SECONDS`). HSTS is
intentionally deferred to WP-13 until HTTPS is confirmed for the deployment
host; this warning is recorded for that hardening work package.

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

## CI provisioning (unresolved)

`.github/workflows/ci.yml` follows the approved toolchain line and uses the
approved offline install commands. GitHub-hosted runners do not provide the
sandbox's read-only `/wheelhouse` or `/opt/clawron/npm-cache`, and the approved
settlement does not define how those sources are distributed to CI. The
workflow therefore does not silently substitute network installs from PyPI or
the npm registry. **Product Owner approval is required** for one of:

- an approved CI provisioning mechanism that makes the locked Python wheels and
  npm cache available to the workflow, including wheels and optional npm
  platform packages matching the CI runner's operating system and CPU
  architecture, or
- an explicitly approved network-dependent CI install policy that still uses
  the committed hashes and `package-lock.json`.

Until that decision is recorded, the offline CI workflow cannot complete on a
standard GitHub-hosted runner (the approved sandbox sources are Linux ARM64).
All other WP-01 checks were executed locally in the approved sandbox.

## Dependency security audit (unresolved)

No approved Python or npm audit tool (`pip-audit`, `npm audit`, ...) is present
in the approved dependency set. The external audit requirement is not silently
skipped: it remains a required external review step before merge, and the CI
workflow emits an explicit warning recording that the audit was not run.
Offline `--no-audit` does not replace this review.

## Repository hygiene

`.gitignore` excludes `.env`, local SQLite databases, private media, backups,
local logs, `static/brand`, `node_modules`, temporary `.npm-cache` copies,
virtualenvs and `staticfiles`. No secrets, customer photos, production dumps or
generated artifacts outside the intended committed CSS and Quill assets belong
in the repository.

Dependency names, exact versions and license identifiers are recorded in
`THIRD_PARTY_NOTICES.md`. Quill's license text is committed alongside its local
assets in `static/vendor/quill/LICENSE`.
