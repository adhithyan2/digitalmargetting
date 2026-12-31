import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow } from './helpers.js';

// v3 Phase 6: guided tutorial on the real Keyword Research practice
// workspace. Needs backend with LASAK_DEMO_ACCOUNTS=true (demo student
// all-unlocked); skips cleanly otherwise.
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

async function openKeywordPractice(page, request) {
  const config = await (await request.get(
    'http://127.0.0.1:5000/api/lasak/demo-config')).json();
  test.skip(!config.demoEnabled, 'LASAK_DEMO_ACCOUNTS not enabled');
  await page.goto('/login');
  await page.getByRole('button', { name: 'Student', exact: true }).click();
  await expect(page).toHaveURL(/\/assignments/);
  const ids = await page.evaluate(async () => {
    const token = localStorage.getItem('token')
      || sessionStorage.getItem('token');
    const headers = { Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json' };
    const api = 'http://127.0.0.1:5000/api/lasak';
    const getJson = async (url) => {
      for (let i = 0; i < 8; i += 1) {
        try {
          const res = await fetch(url, { headers });
          const text = await res.text();
          return JSON.parse(text);
        } catch { await new Promise((r) => { setTimeout(r, 700); }); }
      }
      throw new Error(`API not ready: ${url}`);
    };
    const assignments = await getJson(`${api}/journey/assignments`);
    const aid = assignments.assignments[0].id;
    const map = await getJson(`${api}/journey/assignments/${aid}/map`);
    let topicId = null;
    for (const phase of map.assignment.phases || []) {
      for (const mod of phase.modules || []) {
        for (const topic of mod.topics || []) {
          if (String(mod.code) === '03'
            && /keyword/i.test(topic.title)) topicId = topic.id;
        }
      }
    }
    // Finish Learn via API so Practice opens (server gating).
    const player = await getJson(
      `${api}/journey/assignments/${aid}/topics/${topicId}`);
    const last = player.learn.blocks.length - 1;
    await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
      + '/learn-progress', { method: 'PUT', headers,
        body: JSON.stringify({ position: last }) });
    await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
      + '/complete-learn', { method: 'POST', headers });
    // Reset draft + tutorial so the guided run shows.
    await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
      + '/keyword-practice/draft', { method: 'PUT', headers,
        body: JSON.stringify({ draft: {} }) });
    await fetch(`${api}/journey/topics/${topicId}/tutorial-progress`,
      { method: 'PUT', headers, body: JSON.stringify({
        tutorialKey: 'keyword-research-practice', tutorialVersion: 1,
        status: 'in_progress', currentStep: 0, replay: true }) });
    return { aid, topicId };
  });
  await page.goto(`/assignments/${ids.aid}/topics/${ids.topicId}`);
  await page.getByRole('button', { name: /A\. Practice Tutorial/ }).click();
  await expect(page.getByText('Keyword Research workspace')).toBeVisible();
}

test('keyword practice: tutorial validates real actions to submit',
  async ({ page, request }, testInfo) => {
    await openKeywordPractice(page, request);
    await expect(page.getByText('Simulated data').first()).toBeVisible();
    await expect(page.getByText(/Step 1 of 7/)).toBeVisible();
    await expect(page.locator('[data-avatar-tutorial]')).toBeVisible();
    await page.locator('[data-tutorial-id="keyword-search-input"]').click();
    await expect(page.getByText(/Step 2 of 7/)).toBeVisible();
    await page.locator('[data-tutorial-id="keyword-search-input"]')
      .fill('cake');
    await expect(page.getByText(/Step 3 of 7/)).toBeVisible();
    await page.getByRole('button', { name: 'Search', exact: true }).click();
    await expect(page.getByText(/Step 4 of 7/)).toBeVisible();
    await expect(page.getByText(/simulated\)/).first()).toBeVisible();
    await page.getByLabel(/birthday cake order online coimbatore/)
      .check();
    await expect(page.getByText(/Step 5 of 7/)).toBeVisible();
    await page.locator('[data-tutorial-id="keyword-intent"]')
      .selectOption('transactional');
    await expect(page.getByText(/Step 6 of 7/)).toBeVisible();
    await page.locator('[data-tutorial-id="keyword-page"]')
      .selectOption('order-online');
    await expect(page.getByText(/Step 7 of 7/)).toBeVisible();
    await page.evaluate(() => window.scrollTo(0, 0));
    const name = testInfo.project.name.includes('mobile')
      ? '42-phase6-keyword-mobile.png' : '41-phase6-keyword.png';
    await page.screenshot({ path: `${DEMO_DIR}/${name}` });
    const submitBtn = page.getByRole('button', { name: /Submit .*mapping/ });
    await submitBtn.scrollIntoViewIfNeeded();
    await submitBtn.click();
    await expect(page.getByRole('button', { name: /A\. Practice Tutorial Completed/ })).toBeVisible();
    await expectNoHorizontalOverflow(page);
  });

test('keyword practice: skip and replay tutorial',
  async ({ page, request }) => {
    await openKeywordPractice(page, request);
    // Completed tutorial does not auto-show; Replay brings it back.
    const replay = page.getByRole('button', { name: 'Replay Tutorial' });
    if (await replay.isVisible().catch(() => false)) {
      await replay.click();
    }
    await expect(page.getByText(/Step 1 of 7/)).toBeVisible();
    await page.getByRole('button', { name: 'Skip Tutorial' }).click();
    await expect(page.getByText(/Step 1 of 7/)).toHaveCount(0);
    await expect(page.getByText(/Tutorial skipped/)).toBeVisible();
    // Workspace still usable after skip.
    await expect(page.locator(
      '[data-tutorial-id="keyword-search-input"]')).toBeVisible();
    await expectNoHorizontalOverflow(page);
  });
