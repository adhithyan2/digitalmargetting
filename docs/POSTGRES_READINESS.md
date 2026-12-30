# Postgres / Redis / S3 readiness (Increment 8)

Status as of 2026-12-29, verified locally only. Nothing here was
pushed, deployed, or run against any external account.

## TL;DR

- **Real PostgreSQL: YES, live-verified locally** (embedded
  PostgreSQL 16.2 via the `pgserver` wheel in a throwaway `/tmp`
  venv; no Docker/psql on this machine). Alembic `upgrade head`,
  `seed_lasak.py` (twice, idempotent), and register/login/course-map
  smoke via the Flask test client all passed against it, first at
  `0008_increment7`, then again after `0009_increment8` landed
  mid-run. Head at time of writing: **`0009_increment8`**.
- **Alembic `check` on Postgres: FAILS** (exit 255) — see
  "Known blockers". This step is blocking in CI, so CI will be red
  until the two causes below are fixed. They are in
  models/migrations/`migrations/env.py`, not in infra files.
- **Redis / S3: fake-verified, not live.** No Redis server or S3
  bucket was available/used. `backend/tests/test_increment8_infra.py`
  covers both through injected fakes (always run) plus real
  `fakeredis`/`moto`+`boto3` client-library tests (run when those
  optional packages are installed; CI now installs them).
- **Dependency audits:** `pip-audit` found 31 vulnerabilities in 4
  packages; 30 fixed by pinned bumps (verified by tests), 1 remains
  (Pillow, no fix published). `npm audit` could not run locally
  (registry audit endpoint returned `403 policy_denied`); CI runs it
  report-only until its first real findings are triaged.

## What was live-verified, exactly

Environment probe: no `docker`, `podman`, `psql`, `postgres`,
`initdb`, or `redis-server` on PATH. Python 3.12.3, Node v24.22.1,
npm 10.9.4. Network to PyPI and the npm registry works (the npm
*audit* endpoint specifically is policy-blocked, see below).

Embedded Postgres attempt (succeeded first try, no sudo):

```bash
python3 -m venv /tmp/inc8-venv
/tmp/inc8-venv/bin/pip install pgserver pip-audit fakeredis "moto[s3]" boto3 redis
# holder process (server stops when the owning process exits
# unless cleanup_mode=None):
/tmp/inc8-venv/bin/python -c "
import pgserver, time
srv = pgserver.get_server('/tmp/inc8-pgdata', cleanup_mode=None)
print(srv.get_uri())   # postgresql://postgres:@/postgres?host=/tmp/inc8-pgdata
print(srv.psql('select version();'))
time.sleep(3600)"
# -> PostgreSQL 16.2 on x86_64-pc-linux-gnu
```

Then, from `backend/` with the existing backend venv
(`../../.venv-backend`, i.e. `implementation/.venv-backend`):

```bash
export DATABASE_URL='postgresql://postgres:@/lasak_inc8?host=/tmp/inc8-pgdata'
export FLASK_ENV=testing SECRET_KEY=test-only-secret \
       JWT_SECRET_KEY=test-only-jwt GROQ_API_KEY=test-dummy
# create the temp DB (psycopg2, autocommit): CREATE DATABASE lasak_inc8

../../.venv-backend/bin/python -c \
  "import authz; from alembic.config import main; main(argv=['upgrade','head'])"
# 0001_baseline -> ... -> 0008_increment7, later 0008 -> 0009_increment8
../../.venv-backend/bin/python -c \
  "import authz; from alembic.config import main; main(argv=['current'])"
# 0009_increment8 (head)

../../.venv-backend/bin/python seed_lasak.py
# LASAK seed complete: {'course_id': 1, 'phases': 4, 'modules': 18,
#  'topics': 63, 'skills': 7, 'badges': 7, 'activities': 144,
#  'activityQuestions': 704, 'assignments': 18, 'bossActivities': 17,
#  'lessons': 378, ...}  (second run: lessonsEnriched 0,
#  increment6Created 0 -- idempotent on Postgres too)
```

Smoke via Flask test client against the same Postgres DB
(`create_app({'TESTING': True, 'AUTH_RATE_LIMIT_ENABLED': False})`,
dialect `postgresql+psycopg2`, `alembic_version=0009_increment8`,
row counts modules 18 / topics 63 / activities 144):

- `POST /api/auth/register` -> 201 (409 on re-run: duplicate email,
  expected)
- `POST /api/auth/login` -> 200 with token
- `GET /api/lasak/course/map` (Bearer) -> 200, course
  `lasak-digital-marketing-ai-agents`, phases/modules present
- `GET /api/health` -> 200; `GET /api/ready` -> 200 `ready`
  (database ok, migration ok, redis not_configured, storage local ok)

Pytest subset with `DATABASE_URL=postgresql://...` exported:
`tests/test_lasak.py tests/test_increment6_hardening.py` -> 34 passed.
**Caveat:** `backend/tests/conftest.py` overrides
`SQLALCHEMY_DATABASE_URI` with a temp SQLite file, so the pytest
suite itself still runs on SQLite even when `DATABASE_URL` points at
Postgres — locally and in CI. Postgres coverage today = Alembic
upgrade + seed + the smoke above, *not* the full test suite. Making
conftest honour an opt-in `TEST_DATABASE_URL` is the obvious next
step if full-suite-on-Postgres is wanted; it was out of scope here
(conftest is shared by all workers).

Cleanup: holder process stopped, `/tmp/inc8-pgdata` and the `/tmp`
venv removed after the run. No data persists.

### Reproduce with Docker instead (not run here — no Docker)

```bash
docker compose up -d postgres redis   # healthchecks gate readiness
cd backend
DATABASE_URL=postgresql://padimate:padimate-local-dev-only@localhost:5432/padimate \
  python -c "import authz; from alembic.config import main; main(argv=['upgrade','head'])"
DATABASE_URL=... REDIS_URL=redis://localhost:6379/0 python seed_lasak.py
```

`docker-compose.yml` publishes every port on `127.0.0.1` only, uses
local-dev placeholder secrets (override via `.env`/secret manager
anywhere else), and healthchecks postgres (`pg_isready`), redis
(`redis-cli ping`), and backend (`/api/health`). Increment 8 fix:
the backend service now also installs `redis>=5,<6` — previously
`REDIS_URL` was set but the optional `redis` package was never
installed, so rate limiting silently used the in-memory fallback.
There is still no committed Dockerfile (stock `python:3.12-slim` +
bind mount + pip install on start): fine for local/staging, not a
production image.

## Known blockers (not infra-owned; precise handoff)

`alembic check` against real Postgres fails (exit 255). Two causes:

1. **Pre-existing, 6 redundant unique constraints.** Models declare
   e.g. `slug = db.Column(..., unique=True, index=True)`
   (`lasak_models.LasakCourse`), which SQLAlchemy metadata renders
   as a unique *index* only. The migrations created both a column
   `unique=True` constraint *and* a unique index, so Postgres has
   `lasak_courses_slug_key` etc. that metadata does not know about:
   `code_problems_slug_key`, `lasak_badges_code_key`,
   `lasak_capstone_projects_student_id_key`, `lasak_courses_slug_key`,
   `lasak_skills_code_key`,
   `lasak_xp_transactions_idempotency_key_key`.
   Fix (owner: models/migrations): a new migration dropping those
   six redundant constraints (the unique indexes keep enforcing
   uniqueness), or add matching `UniqueConstraint`s to the models.
   SQLite reflection hides this, which is why it only shows on
   Postgres. This also means **the CI `alembic check` step will
   fail** until fixed — it was left blocking on purpose.
2. **Increment 8 models not registered in `migrations/env.py`.**
   It imports up to `lasak_increment7_models`; the 0009 tables
   (`lasak_analytics_events`, `lasak_content_versions`,
   `lasak_trainer_module_assignments`, `admin.is_trainer`, …) are
   therefore "removed" from metadata's point of view. Fix (owner:
   Increment 8 backend worker): import the increment-8 models
   module in `migrations/env.py`, same pattern as increments 3–7.

Dialect notes from the live run: `config.py`/`migrations/env.py`
already rewrite `postgres://`/`postgresql://` to
`postgresql+psycopg2://`; unix-socket URLs
(`?host=/tmp/...`) pass through fine. Transactional DDL, SERIAL
sequences, seed idempotency, bcrypt/JWT auth, and the course-map
query all behaved identically to SQLite in the paths exercised. No
dialect-specific code changes were needed in infra-owned files.

## Redis / S3 verification

`backend/tests/test_increment8_infra.py` (11 tests):

- Always-on (injected fakes, no server/bucket): key namespacing per
  scope/endpoint/identity, TTL set just past the 60s window,
  sliding-window expiry, Redis failure degrading to the in-memory
  limiter + `redis_health()` = degraded, not-configured health;
  S3 put/get/open/exists/delete/health roundtrip with prefix,
  content-type and file-like bodies, unsafe-key rejection before
  any client call, missing-bucket `StorageError`, degraded health,
  `get_storage` backend selection; CI/compose YAML shape
  (services, healthchecks, localhost-only ports).
- Optional-library (skip if absent): same limiter through
  `fakeredis.FakeRedis`, same storage through `moto.mock_aws()` +
  real `boto3` client.
- Results: `8 passed, 3 skipped` in the plain backend venv;
  `11 passed` with `fakeredis 2.42.1` / `moto 5.2.7` / `boto3
  1.45.9` / PyYAML on `PYTHONPATH`. CI now installs those packages
  so all 11 run there. Neither `redis` nor `boto3` became a runtime
  dependency; both remain optional/lazily imported.
- Not verified: a real Redis server (shared limits across
  processes, reconnect behaviour) and a real S3/S3-compatible
  bucket (credentials chain, endpoint URLs, presigning — the app
  does not presign today). The compose stack provides real Redis
  locally once Docker is available.

## Dependency audits (2026-12-29)

### Python — `pip-audit -r backend/requirements.txt`

Before: **31 known vulnerabilities in 4 packages.**

| Package | Was | Advisories (unique) | Fix | Action |
|---|---|---|---|---|
| Flask-CORS | 5.0.1 | PYSEC-2026-1383, -1384, -1385 (CORS path-matching) | 6.0.0 | **Bumped to `Flask-CORS==6.0.0`** |
| PyJWT | 2.10.1 | PYSEC-2026-120, -175…-179, -4140, -4141, -4144, -4145, -4147…-4149, -4152, -4183, GHSA-pxh4-856f-4h89, PYSEC-2025-183 (disputed, no fix) | up to 2.15.0 | **Bumped to `PyJWT==2.15.0`** |
| python-dotenv | 1.1.0 | PYSEC-2026-2270 (symlink following in `set_key`) | 1.2.2 | **Bumped to `python-dotenv==1.2.2`** |
| Pillow | 13.0.0 (resolved; pin is `Pillow>=10.0.0`) | CVE-2026-137940 (ImageMath int divide/modulo) | none published | **Left; documented.** CI ignores exactly this ID |

Bumps applied identically to `backend/requirements.txt` and the
root `requirements.txt`. Compatibility verified *before* editing
manifests by installing the three new versions into an isolated
`/tmp` target and running
`tests/test_authz.py tests/test_config_and_limits.py
tests/test_increment6_hardening.py` with them first on
`PYTHONPATH`: **47 passed** (Flask-CORS 6.0.0, PyJWT 2.15.0).
Note the shared backend venv still has the old versions installed;
whoever next rebuilds it (`pip install -r requirements-dev.txt`)
picks up the bumps — full-suite re-run after that rebuild is
recommended. Several pins remain unpinned ranges (`pypdf>=5.0.0`,
`requests>=2.32.0`, `Pillow>=10.0.0`, `groq>=0.9.0`,
`psycopg2-binary>=2.9.9`), so pip-audit resolves latest for those;
pinning them would make audits reproducible.

After: `pip-audit -r backend/requirements.txt` -> **1 known
vulnerability** (Pillow CVE-2026-137940, no fix);
with `--ignore-vuln CVE-2026-137940` -> exit 0. That exact command
is the blocking CI step; remove the ignore when a fixed Pillow
ships.

### Frontend — `npm audit`

**Could not run locally.** Exact failure:

```
npm warn audit 403 Forbidden - POST https://registry.npmjs.org/-/npm/v1/security/audits/quick - policy_denied
npm error audit endpoint returned an error
```

The registry itself is reachable (installs/build work); only the
audit endpoint is blocked by this environment's proxy policy, and
it was not circumvented. Lockfile versions at time of writing
include vite 5.4.21, esbuild 0.21.5, axios 1.18.1,
react-router-dom 6.30.4, rollup 4.62.2, postcss 8.4.49 — no
vulnerability claims are made about them without an audit result.
`npm run build` passes locally (13.4s, pre-existing chunk-size
warning only). CI now runs `npm audit --audit-level=high`
report-only (`continue-on-error: true`) after `npm ci`; tighten to
blocking once the first real CI findings are triaged. No
`package.json`/`package-lock.json` changes were made.

## CI (`.github/workflows/ci.yml`)

Verified by YAML parse + local equivalents (GitHub itself not run):
postgres:16-alpine + redis:7-alpine services with healthchecks,
Alembic upgrade + check on Postgres, backend pytest, frontend
`npm ci` + build. Increment 8 additions: pip-audit (blocking,
one documented ignore), npm audit (report-only, see above), and
fakeredis/moto/boto3/pyyaml in the test install so the infra tests
fully run. Expected first-run outcome: **red at `alembic check`**
for the two blockers above; everything else has a passing local
equivalent. `deploy.yml` untouched (its unquoted `on:` parses as
boolean `True` under YAML 1.1 — GitHub handles it; `ci.yml` quotes
`"on"`).

## Increment 9 update (2026-12-30): pytest subset on PostgreSQL

`backend/tests/conftest.py` now honours `TEST_DATABASE_URL`
(use `postgresql+psycopg2://...`; plain `postgresql://` selects the
psycopg3 dialect, which is not installed). Against embedded
PostgreSQL 16.2 (pgserver, local only), fresh DB per run:

- `test_lasak.py + test_authz.py + test_google_ads_sim.py +
  test_lasak_increment3.py`: **82 passed**
- `test_lasak_increment4.py + test_increment6_hardening.py +
  test_increment8_infra.py + test_config_and_limits.py`:
  **61 passed, 3 skipped** (fakeredis/moto absent in that venv)
- `test_increment9_pilot_hardening.py`: **6 passed** (fixture is
  dialect-aware)

Total **149 passed on PostgreSQL**. The remaining test modules
(increment 5/6-content/7/8-pilot/8-trainer, p1 sims, deploy config)
build their own SQLite apps/fixtures, so the *full* suite still runs
on SQLite; converting those fixtures is the remaining step for a
full-suite Postgres CI job. Migrations/seed/smoke on PG were
live-verified in Increment 8 (head 0010 since).

## Increment 10 update (2026-12-30): full suite on PostgreSQL

The remaining step from Increment 9 is done: **every DB-backed test
module now honours `TEST_DATABASE_URL`**, and the full backend suite
passes against embedded PostgreSQL 16.2 (pgserver, local only) in a
single pytest invocation — no per-batch fresh DB needed.

### How isolation works

Modules that build their own app previously each used a separate
temp SQLite file; pointing them all at one shared PostgreSQL database
would collide (each does `create_all` + `seed_lasak`, hand-seeds
unique slugs, and mutates content state). So
`backend/tests/conftest.py` gained
`isolated_test_database_uri(name, sqlite_fallback)`:

- No `TEST_DATABASE_URL` → the historical temp SQLite file,
  unchanged.
- PostgreSQL `TEST_DATABASE_URL` → creates a brand-new database
  `lasak_test_<name>_<pid>_<n>` on that server and returns its URI,
  mirroring the separate SQLite files. Created databases are dropped
  at process exit (`DROP DATABASE ... WITH (FORCE)`, best effort;
  verified: no `lasak_test%` databases remained after the run).
  The connecting role needs `CREATEDB` (true for the pgserver
  superuser and the CI postgres service user); failure raises rather
  than silently falling back, which would fake PostgreSQL coverage.
  Plain `postgresql://`/`postgres://` is normalised to
  `postgresql+psycopg2://` (psycopg3 is not installed).
- A SQLite-file `TEST_DATABASE_URL` gets a per-module sibling file.

Converted to the helper: the conftest session app, Increment 5,
Increment 6 content, Increment 7 content + features, Increment 8
pilot + trainer/video, Increment 9 pilot hardening (previously
shared the conftest DB), the `seed_admin` end-to-end test, and both
Alembic migration tests (`test_lasak.py::test_migration_fresh_upgrade`,
`test_lasak_increment3.py::test_migration_0003_upgrade_downgrade` —
so upgrade-head *and* downgrade/upgrade now run on PostgreSQL too).
Two dialect fixes in test code, assertions unchanged in strength:
the pilot module's hand-written `lasak_analytics_events` DDL is now
dialect-aware (`SERIAL`/`TIMESTAMP` vs `AUTOINCREMENT`/`DATETIME`),
and its JSON-metadata assertion accepts a dict (PostgreSQL) or text
(SQLite).

### Results (HEAD `76dfdc0`, incl. capstone-download tests)

```bash
python3 -m venv /tmp/inc10-venv
/tmp/inc10-venv/bin/pip install pgserver
# holder process (cleanup_mode=None), as in Increment 8:
#   postgresql://postgres:@/postgres?host=/tmp/inc10-pgdata
#   -> PostgreSQL 16.2 on x86_64-pc-linux-gnu

cd backend
TEST_DATABASE_URL='postgresql+psycopg2://postgres:@/postgres?host=/tmp/inc10-pgdata' \
  ../../.venv-backend/bin/python -m pytest tests/ -q
# 307 passed, 2 skipped in 67.29s

../../.venv-backend/bin/python -m pytest tests/ -q   # default SQLite
# 307 passed, 2 skipped in 61.27s
```

The 2 skips in both runs are the optional-library infra tests
(`fakeredis`/`moto` not installed in the backend venv; CI installs
them). No test was weakened, skipped, or made dialect-conditional in
what it asserts.

### What remains SQLite-only, and why

- `test_increment8_pilot.py::test_backup_restore_round_trip` and
  `::test_backup_tamper_fails_checksum`: they test the
  `backup_sqlite`/`restore_sqlite` file-archive feature itself, on
  dummy file bytes with no database connection. SQLite-file-specific
  by design; they run (and pass) in both modes but exercise no
  PostgreSQL. There is no PostgreSQL backup/restore equivalent in
  the codebase to test yet.
- Everything else that does not touch PostgreSQL in PG mode is
  dialect-irrelevant rather than SQLite-only: `test_p1_sims.py`
  (pure simulation logic), `test_deploy_config.py` (YAML shape),
  and most of `test_increment8_infra.py` (injected fakes/YAML) use
  no database at all.

So a full-suite PostgreSQL CI job is now just: start postgres, set
`TEST_DATABASE_URL` to a database whose role has `CREATEDB`, run
`pytest tests/`. (The `alembic check` blockers above are a separate
CI step and are unaffected by this change.)

## Increment 11 update (2026-12-30): Postgres backup/restore + admin API

The SQLite-only remainder from Increment 10 is closed: Postgres
backup/restore is implemented and live-verified against embedded
PostgreSQL 16.2 (pgserver; `pg_dump`/`pg_restore` from its
`pginstall/bin`, located via `LASAK_PG_BIN_DIR` or PATH).

`backend/scripts/backup_restore.py`:
- `backup_postgres`: `pg_dump -Fc` to `lasak-pg-YYYYmmdd-HHMMSS.dump`
  (refuses overwrite) plus a `.manifest.json` sidecar
  (format version, kind, created_at, database name only — no
  host/credentials — sha256 + size). Partial files are removed on
  failure; the password travels via `PGPASSWORD` env only and is
  scrubbed from error output.
- `verify_postgres_archive` / CLI `verify` on a `.dump`: manifest
  presence/format, sha256 + size, and `pg_restore --list`
  structural validation when the binary is available.
  Tampered/corrupt archives are rejected before anything is touched.
- `restore_postgres`: verifies first, refuses when the manifest
  database name differs from the configured `DATABASE_URL` unless
  `--allow-different-database` (CLI) / `allowDifferentDatabase`
  (API) is explicitly passed, then `pg_restore --clean --if-exists`.
- Missing `pg_dump`/`pg_restore` now raises a clear admin-facing
  error (CLI exits nonzero) instead of the old print-and-succeed
  dry-run fallback; `--dry-run` still prints the exact command.
- Unix-socket URLs (`?host=/path`) and `sslmode` are honoured.
  SQLite backup/restore behaviour is unchanged.

Admin API (`backend/routes/lasak_pilot.py`, platform admin only —
anonymous 401, student/staff 403), wired into LASAK Admin →
Backups tab:
- `GET /api/lasak/admin/backup/status`,
  `POST /api/lasak/admin/backup` (configured DB only),
  `GET /api/lasak/admin/backup/archives`,
  `POST /api/lasak/admin/backup/verify`,
  `POST /api/lasak/admin/backup/restore` (requires
  `confirm: "RESTORE"`, verifies before disposing connections,
  targets only the configured database; filename must be a known
  pattern basename inside `LASAK_BACKUP_DIR`, symlink escape
  rejected). No filesystem paths or credentials in responses.
- Restore replaces live data: maintenance window / stop other app
  instances first. `LASAK_BACKUP_DIR` defaults to `backend/backups`
  (pilot/local; ephemeral on Render — managed Postgres backups
  remain primary, see docs/DEPLOY_OPTION_A.md).

Tests (`backend/tests/test_increment11_pg_backup.py`, 12 tests):
command construction (socket host, sslmode, no password in argv),
authoritative `LASAK_PG_BIN_DIR`, missing-binary loud failure +
CLI nonzero exit, overwrite refusal, password scrubbing + partial
cleanup, tamper/missing-manifest rejection, different-database
refusal, structurally corrupt dump rejection, live PG
backup→mutate→restore round-trip + tamper rejection, and API
authz/status/create-list-verify-restore flow.

Results (2026-12-30, local only):
- Full pytest SQLite: **317 passed, 4 skipped** (2 optional-library
  infra + 2 live-PG backup tests skip without PG/binaries).
- Full pytest embedded PostgreSQL 16.2 with
  `LASAK_PG_BIN_DIR` set: **319 passed, 2 skipped** (only the
  optional-library infra tests skip).
- Playwright E2E is now self-contained (`npm run test:e2e` seeds a
  throwaway DB, registers the student, seeds admin, starts/stops
  its own backend): **30 passed, 0 skipped**, clean run and rerun.

Still unverified: backup/restore against a managed/cloud Postgres
(Render) and with real S3 uploads (bucket versioning path), real
Redis, npm audit (CI-only), Pillow CVE-2026-137940 (no fix).
Content remains draft pending trainer verification; no real videos.
