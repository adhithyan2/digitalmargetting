import { spawn, spawnSync } from 'node:child_process';
import {
  existsSync, mkdirSync, openSync, readFileSync, rmSync, writeFileSync,
} from 'node:fs';
import { homedir } from 'node:os';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ADMIN, API_BASE, STUDENT } from './helpers.js';
import { INTERCEPT } from './fixtures.js';

// Self-contained E2E setup (Increment 11): `npm run test:e2e` needs no manual
// seeding or pre-registered accounts.
//
// Behaviour:
// - E2E_SKIP_SETUP=1, or E2E_API_URL / E2E_BASE_URL pointing at a
//   non-localhost host: do nothing (the caller owns that environment).
// - Backend already healthy at http://127.0.0.1:5000: reuse it, but still
//   ensure the student account exists (register via API, 409 is fine) and
//   that student + admin logins work. Admin cannot be created via the API,
//   so a failed admin login here fails the run loudly (seed admin, or stop
//   that backend and let this setup start its own).
// - No backend running: start one against a FRESH throwaway SQLite DB
//   (default ~/.cache/lasak-e2e.db, override E2E_DB_PATH; the dev DB is
//   never touched), run seed_lasak.py + seed_admin.py, register the
//   student, and record the PID in test-results/e2e-setup-state.json so
//   global-teardown.js stops only a backend this setup started. A fresh
//   DB per run keeps specs that mutate state (verify draft, bookmarks)
//   deterministic and re-runnable without manual cleanup.
// - A leftover backend from a previous crashed run (state file + PID whose
//   cmdline is this repo's backend/app.py) is stopped first so the fresh
//   DB guarantee still holds.
const here = dirname(fileURLToPath(import.meta.url));
const FRONTEND_DIR = resolve(here, '..');
const BACKEND_DIR = resolve(here, '../../backend');
const STATE_FILE = resolve(FRONTEND_DIR, 'test-results/e2e-setup-state.json');
const LOG_FILE = resolve(FRONTEND_DIR, 'test-results/e2e-backend.log');
const HEALTH_URL = 'http://127.0.0.1:5000/api/health';
const DB_PATH = process.env.E2E_DB_PATH || resolve(homedir(), '.cache/lasak-e2e.db');

function isLocalUrl(value) {
  if (!value) return true;
  try {
    const { hostname } = new URL(value);
    return hostname === '127.0.0.1' || hostname === 'localhost';
  } catch {
    return false;
  }
}

function log(message) {
  console.log(`[e2e setup] ${message}`);
}

function fail(message) {
  throw new Error(`[e2e setup] ${message}`);
}

async function fetchJson(url, options = {}, timeoutMs = 5_000) {
  const response = await fetch(url, {
    ...options,
    signal: AbortSignal.timeout(timeoutMs),
  });
  const text = await response.text();
  let body = null;
  try { body = JSON.parse(text); } catch { /* non-JSON body */ }
  return { status: response.status, body, text };
}

async function backendHealthy() {
  try {
    const { status, body } = await fetchJson(HEALTH_URL, {}, 2_000);
    return status === 200 && body?.status === 'healthy';
  } catch {
    return false;
  }
}

// True when `pid` is a live process running this repo's backend/app.py.
// Guards against killing a recycled PID from a stale state file.
function isOurBackend(pid) {
  if (!pid || !Number.isInteger(pid)) return false;
  if (process.platform !== 'linux') {
    // No /proc to verify identity; fall back to liveness (the state file
    // is written fresh each run, so PID reuse is a narrow race).
    try { process.kill(pid, 0); return true; } catch { return false; }
  }
  try {
    const cmdline = readFileSync(`/proc/${pid}/cmdline`, 'utf8');
    return cmdline.includes(resolve(BACKEND_DIR, 'app.py'));
  } catch {
    return false; // dead, or PID recycled by something else
  }
}

function killProcessGroup(pid, signal) {
  try { process.kill(-pid, signal); return true; } catch { /* not a group leader */ }
  try { process.kill(pid, signal); return true; } catch { return false; }
}

async function stopBackend(pid, label) {
  if (!isOurBackend(pid)) return;
  log(`stopping ${label} backend (pid ${pid})`);
  killProcessGroup(pid, 'SIGTERM');
  for (let i = 0; i < 20 && isOurBackend(pid); i += 1) {
    await new Promise((r) => { setTimeout(r, 250); });
  }
  if (isOurBackend(pid)) killProcessGroup(pid, 'SIGKILL');
}

function readState() {
  try { return JSON.parse(readFileSync(STATE_FILE, 'utf8')); } catch { return null; }
}

function writeState(state) {
  mkdirSync(dirname(STATE_FILE), { recursive: true });
  writeFileSync(STATE_FILE, `${JSON.stringify(state, null, 2)}\n`);
}

function findPython() {
  const candidates = [
    process.env.E2E_PYTHON,
    resolve(here, '../../../.venv-backend/bin/python'),
    resolve(homedir(), '.cache/lasak-venv/bin/python'),
    resolve(BACKEND_DIR, 'venv/bin/python'),
    resolve(BACKEND_DIR, '.venv/bin/python'),
  ].filter(Boolean);
  return candidates.find((candidate) => existsSync(candidate)) || 'python3';
}

function backendEnv() {
  return {
    ...process.env,
    DATABASE_URL: `sqlite:///${DB_PATH}`,
    SECRET_KEY: 'lasak-e2e-local-secret',
    JWT_SECRET_KEY: 'lasak-e2e-local-jwt-secret',
    FLASK_ENV: 'development', // DB_AUTO_CREATE on outside production
    HOST: '127.0.0.1',
    PORT: '5000',
    // Many logins across both projects would trip the default 10/min auth
    // limit; this is a throwaway local DB, so turn rate limiting off.
    AUTH_RATE_LIMIT_ENABLED: 'false',
    AI_RATE_LIMIT_ENABLED: 'false',
    // vite preview origin (non-intercept mode) is not in the dev CORS list.
    CORS_ORIGINS: 'http://127.0.0.1:4173,http://localhost:4173,'
      + 'http://127.0.0.1:5173,http://localhost:5173',
    // Empty values win over backend/.env (dotenv does not override), so a
    // developer's real keys/services are never used by the E2E backend.
    GROQ_API_KEY: '',
    REDIS_URL: '',
    SENTRY_DSN: '',
  };
}

function runSeed(python, script, extraEnv, label) {
  log(`running ${label}…`);
  const result = spawnSync(python, [resolve(BACKEND_DIR, script)], {
    cwd: BACKEND_DIR,
    env: { ...backendEnv(), ...extraEnv },
    encoding: 'utf8',
    timeout: 180_000,
  });
  const output = `${result.stdout || ''}${result.stderr || ''}`.trim();
  if (result.status !== 0) {
    fail(`${label} failed (exit ${result.status}):\n${output}`);
  }
  if (output) log(output.split('\n').at(-1));
}

async function waitForHealth(child) {
  const deadline = Date.now() + 90_000;
  while (Date.now() < deadline) {
    if (child.exitCode !== null) {
      fail(`backend exited early (code ${child.exitCode}); see ${LOG_FILE}`);
    }
    if (await backendHealthy()) return;
    await new Promise((r) => { setTimeout(r, 500); });
  }
  fail(`backend did not become healthy within 90s; see ${LOG_FILE}`);
}

async function startBackend() {
  const python = findPython();
  log(`no backend on :5000 — starting one (python: ${python})`);
  log(`fresh throwaway DB: ${DB_PATH}`);
  mkdirSync(dirname(DB_PATH), { recursive: true });
  for (const suffix of ['', '-wal', '-shm', '-journal']) {
    rmSync(`${DB_PATH}${suffix}`, { force: true });
  }

  runSeed(python, 'seed_lasak.py', {}, 'seed_lasak.py');
  runSeed(python, 'seed_admin.py', {
    ADMIN_EMAIL: ADMIN.email,
    ADMIN_PASSWORD: ADMIN.password,
  }, 'seed_admin.py');

  mkdirSync(dirname(LOG_FILE), { recursive: true });
  const logFd = openSync(LOG_FILE, 'w');
  const child = spawn(python, [resolve(BACKEND_DIR, 'app.py')], {
    cwd: BACKEND_DIR,
    env: backendEnv(),
    detached: true, // own process group so teardown can kill the tree
    stdio: ['ignore', logFd, logFd],
  });
  child.unref();
  writeState({
    startedBackend: true,
    pid: child.pid,
    dbPath: DB_PATH,
    startedAt: new Date().toISOString(),
  });
  await waitForHealth(child);
  log(`backend healthy (pid ${child.pid}, log: ${LOG_FILE})`);
}

async function ensureStudent() {
  const collegesRes = await fetchJson(`${API_BASE}/college/public-colleges`);
  const colleges = collegesRes.body?.colleges || [];
  const college = colleges.find((c) => c.departments?.length) || colleges[0];
  if (!college) {
    fail('no college seeded (GET /api/college/public-colleges is empty). '
      + 'Run backend/seed_lasak.py against that backend, or stop it so '
      + 'this setup can start its own seeded backend.');
  }
  const department = college.departments?.[0];
  if (!department) {
    fail(`seeded college "${college.name}" has no departments; `
      + 'registration cannot proceed. Re-seed with seed_lasak.py.');
  }

  const register = await fetchJson(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      first_name: 'E2E',
      last_name: 'Student',
      email: STUDENT.email,
      password: STUDENT.password,
      college_id: college.id,
      department,
    }),
  });
  if (register.status === 201) {
    log(`registered student ${STUDENT.email}`);
  } else if (register.status === 409) {
    log(`student ${STUDENT.email} already registered`);
  } else {
    fail(`student registration failed (HTTP ${register.status}): ${register.text}`);
  }

  const login = await fetchJson(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ email: STUDENT.email, password: STUDENT.password }),
  });
  if (login.status !== 200) {
    fail(`student login check failed (HTTP ${login.status}) for ${STUDENT.email}. `
      + 'The account exists but the E2E password does not match — fix '
      + 'E2E_STUDENT_PASSWORD, or stop the backend so setup starts a fresh DB.');
  }
  log('student login verified');
}

async function ensureAdmin(startedBySetup) {
  const login = await fetchJson(`${API_BASE}/auth/admin/login`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ email: ADMIN.email, password: ADMIN.password }),
  });
  if (login.status === 200) {
    log('admin login verified');
    return;
  }
  if (startedBySetup) {
    fail(`admin login check failed (HTTP ${login.status}) even though `
      + 'seed_admin.py ran — check the seed output above.');
  }
  fail(`admin login failed (HTTP ${login.status}) for ${ADMIN.email} on the `
    + 'already-running backend, and admins cannot be created via the API. '
    + 'Either seed it (ADMIN_EMAIL/ADMIN_PASSWORD + backend/seed_admin.py, '
    + 'matching E2E_ADMIN_EMAIL/E2E_ADMIN_PASSWORD) or stop that backend '
    + 'so this setup can start its own seeded one.');
}

function ensureBuild() {
  // Intercept mode serves frontend/build from disk. The config webServer
  // also builds, but build here if missing so ordering never matters.
  if (!INTERCEPT || existsSync(resolve(FRONTEND_DIR, 'build/index.html'))) return;
  log('frontend/build missing — running npm run build…');
  const result = spawnSync('npm', ['run', 'build'], {
    cwd: FRONTEND_DIR, stdio: 'inherit', timeout: 300_000,
  });
  if (result.status !== 0) fail(`npm run build failed (exit ${result.status})`);
}

export default async function globalSetup() {
  if (process.env.E2E_SKIP_SETUP === '1') {
    log('E2E_SKIP_SETUP=1 — skipping backend/account setup');
    writeState({ startedBackend: false, skipped: true });
    return;
  }
  if (!isLocalUrl(process.env.E2E_API_URL) || !isLocalUrl(process.env.E2E_BASE_URL)) {
    log('E2E_API_URL/E2E_BASE_URL point elsewhere — skipping local setup');
    writeState({ startedBackend: false, skipped: true });
    return;
  }
  if (process.env.E2E_API_URL && new URL(process.env.E2E_API_URL).port !== '5000') {
    log(`E2E_API_URL=${process.env.E2E_API_URL} is not :5000 — skipping local setup`);
    writeState({ startedBackend: false, skipped: true });
    return;
  }

  ensureBuild();

  // Leftover backend from a previous run of this setup: stop it so this
  // run gets a fresh DB instead of silently reusing mutated state.
  const previous = readState();
  if (previous?.startedBackend && isOurBackend(previous.pid)) {
    await stopBackend(previous.pid, 'leftover');
  }

  let startedBySetup = false;
  if (await backendHealthy()) {
    log('backend already running on :5000 — reusing it (not started by setup)');
    writeState({ startedBackend: false, reusedBackend: true });
  } else {
    await startBackend();
    startedBySetup = true;
  }

  await ensureStudent();
  await ensureAdmin(startedBySetup);
  log('ready');
}
