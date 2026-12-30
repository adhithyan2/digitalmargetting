import { execSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { resolve } from 'node:path';
import { test, expect } from './fixtures.js';
import {
  API_BASE, STUDENT, expectNoHorizontalOverflow, loginAsStudent,
} from './helpers.js';

// Increment 22: optimisation-challenge loop on Google Ads results.
// Module 06 is sequentially locked for a fresh E2E student, so unlock
// Modules 01-05 in the throwaway E2E DB (same shortcut the backend
// tests use). Skips when that DB is not the one being served.
const DB_PATH = process.env.E2E_DB_PATH
  || resolve(homedir(), '.cache/lasak-e2e.db');
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;
const REASON = 'CPA and CTR evidence from the results show wasted spend, '
  + 'so this fix should improve conversion rate and ROAS toward '
  + 'profitable purchases because the budget stops leaking.';

function unlockModule06() {
  if (!existsSync(DB_PATH)) return false;
  const script = `
import json, sqlite3, sys
db = sqlite3.connect(sys.argv[1])
row = db.execute("select id from students where email=?",
                 (sys.argv[2],)).fetchone()
if not row:
    sys.exit(2)
student_id = row[0]
steps = json.dumps(["learn", "watch", "explore", "practice",
                    "challenge", "results"])
topics = db.execute(
    "select t.id from lasak_topics t join lasak_modules m "
    "on m.id = t.module_id where m.number < 6").fetchall()
for (topic_id,) in topics:
    db.execute(
        "insert or ignore into lasak_topic_progress "
        "(student_id, topic_id, state, steps_completed, best_score, "
        "stars, attempts, updated_at) values (?,?, 'completed', ?, "
        "100, 3, 1, datetime('now'))",
        (student_id, topic_id, steps))
db.commit()
`;
  try {
    execSync(`python3 - ${JSON.stringify(DB_PATH)} `
      + JSON.stringify(STUDENT.email),
    { input: script, stdio: ['pipe', 'pipe', 'pipe'] });
    return true;
  } catch {
    return false;
  }
}

test('optimisation challenge: diagnose, fix with reasons, re-simulate, compare',
  async ({ page }) => {
    test.skip(!unlockModule06(),
      'throwaway E2E DB not available to unlock Module 06');
    await loginAsStudent(page);

    // Submit a deliberately weak campaign via the API (builder UI is
    // covered elsewhere), then drive the challenge on its results page.
    const attemptId = await page.evaluate(async (apiBase) => {
      const keywords = ['kw-free-clothes', 'kw-smartphones', 'kw-watches',
        'kw-running-shoes', 'kw-fashion-course', 'kw-clothing-jobs',
        'kw-sewing-machine', 'kw-catalogue-pdf',
        'kw-start-clothing-business', 'kw-buy-cotton-tshirts',
        'kw-buy-kurtis', 'kw-sarees'];
      const config = {
        objective: 'traffic', monthlyBudget: 20000,
        biddingStrategy: 'maximize_clicks',
        adGroups: [{
          name: 'Campaign 1', keywordIds: keywords,
          matchTypes: Object.fromEntries(keywords.map((k) => [k, 'broad'])),
        }],
        headlines: ['hl-free-clothes', 'hl-welcome', 'hl-best-quality'],
        descriptions: ['ds-many-products'], negativeKeywords: [],
        sitelinks: [], callouts: [],
        landingPageId: 'lp-mobile-accessories',
        conversionTracking: false, explanation: {},
      };
      const res = await fetch(`${apiBase}/lasak/simulations/google-ads/submit`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('token')
            || sessionStorage.getItem('token')}`,
        },
        body: JSON.stringify({ config, mode: 'guided' }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(JSON.stringify(body));
      return body.attempt.id;
    }, API_BASE);

    await page.goto(`/simulate/google-ads/results/${attemptId}`);
    const panel = page.getByLabel('Optimisation challenge',
      { exact: true });
    await expect(panel.getByRole('heading',
      { name: 'Optimisation challenge' })).toBeVisible();
    await expect(panel.getByText('High cost per acquisition'))
      .toBeVisible();

    const selects = panel.locator('select');
    const reasons = panel.locator('textarea');
    const count = await selects.count();
    expect(count).toBeGreaterThanOrEqual(3);
    for (let i = 0; i < count; i += 1) {
      const value = await selects.nth(i)
        .locator('option').nth(1).getAttribute('value');
      await selects.nth(i).selectOption(value);
      await reasons.nth(i).fill(REASON);
    }
    await panel.getByRole('button',
      { name: 'Apply fixes & re-simulate' }).click();

    await expect(panel.getByText(/Reasoning score \d+\/100/))
      .toBeVisible();
    await expect(panel.getByLabel('Before and after comparison'))
      .toBeVisible();
    await expect(panel.getByLabel('Reasoning rubric')).toBeVisible();
    await expect(panel.getByText(/\+\d+ XP/).first()).toBeVisible();
    await expect(panel.getByLabel('Optimisation challenge history'))
      .toContainText('Reasoning');
    await expectNoHorizontalOverflow(page);

    if (process.env.DEMO_CAPTURE
      && page.viewportSize().width >= 640) {
      await panel.scrollIntoViewIfNeeded();
      await page.waitForTimeout(500);
      await page.screenshot({
        path: `${DEMO_DIR}/31-optimisation-challenge.png`,
      });
    }
  });
