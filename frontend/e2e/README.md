# LASAK E2E + visual QA (Playwright)

Critical-flow and screenshot specs. They run against a **local, seeded**
backend + the built frontend. Never point them at a real deployment — they
register accounts and mutate content (verify draft items, bookmarks).

## Run (single command, self-contained)

```bash
cd frontend
npm install                       # one-time
npx playwright install chromium   # one-time, normal machines
# Muse runtime cell: the Chromium download is policy-blocked; the config
# automatically uses /opt/hatch/bin/hatch-chromium-sandbox when present
# (override with PLAYWRIGHT_CHROMIUM_PATH).

npm run test:e2e          # desktop-1280 + mobile-390, all specs
npm run test:e2e:visual   # screenshots only -> ~/workspace/lasak-edu/visual-qa/
```

No manual seeding or pre-registered accounts needed. `e2e/global-setup.js`
runs before the specs:

- **No backend on http://127.0.0.1:5000** — setup starts one itself against
  a **fresh throwaway SQLite DB** (default `~/.cache/lasak-e2e.db`, override
  with `E2E_DB_PATH`; your dev DB is never touched), runs
  `backend/seed_lasak.py` + `backend/seed_admin.py`, registers the student
  account via the API, and verifies student + admin logins. Auth/AI rate
  limiting is disabled for this backend and `GROQ_API_KEY`/`REDIS_URL`/
  `SENTRY_DSN` are blanked so `backend/.env` values are never used.
  `e2e/global-teardown.js` then stops **only** that backend (PID recorded
  in `frontend/test-results/e2e-setup-state.json`; backend log in
  `frontend/test-results/e2e-backend.log`). The DB file is left behind for
  debugging and deleted/re-seeded on the next run, so re-runs are
  deterministic even though specs mutate state.
- **Backend already running on :5000** — setup reuses it and leaves it
  running afterwards. It still ensures the student account exists
  (register via API; already-registered is fine) and verifies both logins.
  Admins cannot be created via the API: if the admin login fails, the run
  fails immediately with instructions — seed the admin yourself
  (`ADMIN_EMAIL`/`ADMIN_PASSWORD` + `backend/seed_admin.py`, matching
  `E2E_ADMIN_EMAIL`/`E2E_ADMIN_PASSWORD`) or stop that backend and let
  setup start its own. Note a reused backend's DB accumulates spec
  mutations across runs; stop it for a guaranteed-fresh run.
- A leftover backend from a previous crashed run of this setup is detected
  (state file + PID) and stopped first, so the fresh-DB guarantee holds.

Python for the spawned backend: `E2E_PYTHON` if set, else the first of
`../../.venv-backend/bin/python` (relative to `frontend/` — the Muse
workspace layout), `~/.cache/lasak-venv/bin/python`, `backend/venv`,
`backend/.venv`, then `python3`. It needs `backend/requirements.txt`
installed.

The frontend is built + served by the config's `webServer`
(`vite preview` on :4173). In sandbox/intercept mode (see `fixtures.js`)
the build is served from disk instead; setup runs `npm run build` itself
if `frontend/build/index.html` is missing.

Default accounts (local only, override via env): student
`e2e.student@example.com`, admin `e2e.admin@example.com` — passwords are
the defaults in `e2e/helpers.js`.

## Env overrides

| Var | Effect |
| --- | --- |
| `E2E_SKIP_SETUP=1` | Skip all backend/account setup; you own seeding + accounts. Missing-seed specs skip instead of failing. |
| `E2E_BASE_URL` | Use an already-running frontend instead of `vite preview`. Non-localhost also skips setup. |
| `E2E_API_URL` | API base (default `http://127.0.0.1:5000/api`). Non-localhost or non-:5000 skips local setup. |
| `E2E_STUDENT_EMAIL` / `E2E_STUDENT_PASSWORD` | Student account setup registers/verifies. |
| `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD` | Admin account setup seeds (own backend) / verifies. |
| `E2E_DB_PATH` | Throwaway DB path for a setup-started backend. |
| `E2E_PYTHON` | Python interpreter for seeds + spawned backend. |
| `E2E_INTERCEPT=0/1` | Force intercept mode off/on (see `fixtures.js`). |
| `PLAYWRIGHT_CHROMIUM_PATH` | Chromium executable override. |
| `VISUAL_QA_DIR` | Screenshot output dir. |
