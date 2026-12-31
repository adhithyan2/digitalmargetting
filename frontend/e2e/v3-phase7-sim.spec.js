import { test, expect } from './fixtures.js';
import { expectNoHorizontalOverflow } from './helpers.js';

// v3 Phase 7: full-screen Keyword Research simulation. Needs backend
// with LASAK_DEMO_ACCOUNTS=true; skips cleanly otherwise. Note: the
// demo student may already have a submitted attempt from a prior run;
// then the shell shows the submitted/pending state (also asserted).
const DEMO_DIR = process.env.DEMO_DIR
  || `${process.env.HOME}/workspace/lasak-edu/demo`;

test('full-screen sim: brief, workspace, autosave, submit',
  async ({ page, request }, testInfo) => {
    const config = await (await request.get(
      'http://127.0.0.1:5000/api/lasak/demo-config')).json();
    test.skip(!config.demoEnabled, 'LASAK_DEMO_ACCOUNTS not enabled');
    await page.goto('/login');
    await page.getByRole('button', { name: 'Student', exact: true })
      .click();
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
            return JSON.parse(await res.text());
          } catch {
            await new Promise((r) => { setTimeout(r, 700); });
          }
        }
        throw new Error(`API not ready: ${url}`);
      };
      const assignments = await getJson(`${api}/journey/assignments`);
      const aid = assignments.assignments[0].id;
      const map = await getJson(
        `${api}/journey/assignments/${aid}/map`);
      let topicId = null;
      for (const phase of map.assignment.phases || []) {
        for (const mod of phase.modules || []) {
          for (const topic of mod.topics || []) {
            if (String(mod.code) === '03'
              && /keyword/i.test(topic.title)) topicId = topic.id;
          }
        }
      }
      const player = await getJson(
        `${api}/journey/assignments/${aid}/topics/${topicId}`);
      const last = player.learn.blocks.length - 1;
      await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
        + '/learn-progress', { method: 'PUT', headers,
          body: JSON.stringify({ position: last }) });
      await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
        + '/complete-learn', { method: 'POST', headers });
      await fetch(`${api}/journey/assignments/${aid}/topics/${topicId}`
        + '/keyword-practice/submit', { method: 'POST', headers,
          body: JSON.stringify({ draft: {
            query: 'cake', searched: true,
            primaryKeyword: 'birthday cake order online coimbatore',
            intent: 'transactional', mappedPage: 'order-online' } }) });
      return { aid, topicId };
    });
    await page.goto(`/assignments/${ids.aid}/topics/${ids.topicId}`);
    await page.getByRole('button', { name: /C\. Simulate/ }).click();
    await page.getByRole('button',
      { name: /Start full-screen simulation/ }).click();
    await expect(page).toHaveURL(/\/sim\/\d+\/\d+/);
    // Full-screen: no student nav, brief + exit visible.
    await expect(page.getByRole('button',
      { name: 'Exit Simulation' })).toBeVisible();
    if (testInfo.project.name === 'mobile-390') {
      await page.getByRole('tab', { name: 'Brief' }).click();
      await expect(page.getByText('Client brief')).toBeVisible();
      await expect(page.getByText(/Sweet Crumb Bakery/).first())
        .toBeVisible();
      await page.getByRole('tab', { name: 'Workspace' }).click();
    } else {
      await expect(page.getByText('Client brief')).toBeVisible();
    }
    await expect(page.getByRole('link', { name: 'Assignments' }))
      .toHaveCount(0);
    await expectNoHorizontalOverflow(page);

    const submitted = page.getByText(/Passed|Pending review/).first();
    if (await submitted.isVisible().catch(() => false)) {
      await expect(submitted).toBeVisible();
      return;
    }
    await page.getByLabel('Business description').fill(
      'Sweet Crumb Bakery sells custom cakes in Coimbatore for '
      + 'birthdays and weddings.');
    await page.getByLabel('Target audience').fill(
      'Families and offices ordering cakes in Coimbatore.');
    await page.getByLabel('Search seed keyword').fill('cake');
    await page.getByRole('button', { name: /Search keywords/ }).click();
    await page.getByRole('button', {
      name: /Set birthday cake order online coimbatore as primary/,
    }).click();
    await page.getByLabel('Primary search intent')
      .selectOption('transactional');
    await page.getByLabel('Mapped page').first()
      .selectOption('order-online');
    await page.getByLabel('Strategy rationale').fill(
      'Target transactional long-tail keywords first for orders, '
      + 'support with commercial comparison pages, review monthly.');
    await expect(page.getByText('Autosaved ✓')).toBeVisible();
    await page.screenshot({
      path: `${DEMO_DIR}/43-phase7-sim${testInfo.project.name === 'mobile-390' ? '-mobile' : ''}.png`,
      fullPage: true });
    // Resume after refresh.
    await page.reload();
    await expect(page.getByLabel('Business description'))
      .toHaveValue(/Sweet Crumb Bakery sells/);
    await page.getByRole('button', { name: 'Submit', exact: true })
      .click();
    await expect(page.getByRole('dialog')).toBeVisible();
    await page.getByRole('dialog')
      .getByRole('button', { name: 'Submit', exact: true }).click();
    await expect(page.getByText('Passed').first()).toBeVisible();
    // XP shown on first mastery; retry attempts may show none (no double XP).
    await page.screenshot({
      path: `${DEMO_DIR}/44-phase8-result${testInfo.project.name === 'mobile-390' ? '-mobile' : ''}.png`,
      fullPage: true });
  });
