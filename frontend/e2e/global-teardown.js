import { readFileSync, rmSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Stops only a backend that global-setup.js started (recorded in the state
// file). A backend that was already running before the suite is left alone.
// The throwaway DB file is kept for post-mortem debugging; the next run
// deletes and re-seeds it.
const here = dirname(fileURLToPath(import.meta.url));
const BACKEND_DIR = resolve(here, '../../backend');
const STATE_FILE = resolve(here, '../test-results/e2e-setup-state.json');

function isOurBackend(pid) {
  if (!pid || !Number.isInteger(pid)) return false;
  if (process.platform !== 'linux') {
    try { process.kill(pid, 0); return true; } catch { return false; }
  }
  try {
    return readFileSync(`/proc/${pid}/cmdline`, 'utf8')
      .includes(resolve(BACKEND_DIR, 'app.py'));
  } catch {
    return false; // already dead, or PID recycled by something else
  }
}

export default async function globalTeardown() {
  let state = null;
  try { state = JSON.parse(readFileSync(STATE_FILE, 'utf8')); } catch { /* none */ }
  if (!state?.startedBackend || !isOurBackend(state.pid)) {
    if (state) rmSync(STATE_FILE, { force: true });
    return;
  }
  console.log(`[e2e teardown] stopping backend started by setup (pid ${state.pid})`);
  try { process.kill(-state.pid, 'SIGTERM'); } catch {
    try { process.kill(state.pid, 'SIGTERM'); } catch { /* already gone */ }
  }
  for (let i = 0; i < 20 && isOurBackend(state.pid); i += 1) {
    await new Promise((r) => { setTimeout(r, 250); });
  }
  if (isOurBackend(state.pid)) {
    try { process.kill(-state.pid, 'SIGKILL'); } catch {
      try { process.kill(state.pid, 'SIGKILL'); } catch { /* already gone */ }
    }
  }
  rmSync(STATE_FILE, { force: true });
}
